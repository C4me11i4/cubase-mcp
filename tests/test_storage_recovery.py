"""Storage regression: plain synthetic bytes, isolated temp state, no DAW."""
import os
from pathlib import Path
import tempfile
import unittest
from datetime import timezone, timedelta
from unittest.mock import patch
from cubase_mcp import storage
from cubase_mcp.errors import IntegrationError


class StorageRecoveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.state = self.root / "state"
        env = patch.dict(os.environ, CUBASE_PIAPRO_STATE_DIR=str(self.state))
        env.start()
        self.addCleanup(env.stop)
        clock = patch.object(storage, "ZoneInfo", return_value=timezone(timedelta(hours=8)))
        clock.start()
        self.addCleanup(clock.stop)

    def populate(self, old_bytes=b'old synthetic bytes'):
        target = self.root / "target.dat"
        target.write_bytes(old_bytes)
        first = storage.backup_file(target)
        for i in range(102):
            target.write_bytes(f"synthetic {i}".encode())
            storage.backup_file(target)
        target.write_bytes(b"current synthetic bytes")
        return target, first

    def test_restore_known_receipt_older_than_listing_limit(self):
        target, first = self.populate()
        recent = storage.list_backups(str(target))
        self.assertEqual(len(recent), 100)
        self.assertNotIn(first["backup_path"], [r["backup_path"] for r in recent])
        result = storage.restore_backup(first["backup_path"], str(target),
                                        storage.digest(target.read_bytes()))
        self.assertEqual(target.read_bytes(), b"old synthetic bytes")
        self.assertEqual(result["sha256"], first["sha256"])
        self.assertEqual(Path(result["backup"]["backup_path"]).read_bytes(),
                         b"current synthetic bytes")

    def test_restore_rejects_old_hash_target_and_tampered_backup(self):
        target, first = self.populate()
        other = self.root / "other.dat"
        other.write_bytes(b"unrelated")
        for dst, expect in ((other, storage.digest(other.read_bytes())),):
            with self.assertRaisesRegex(IntegrationError, "BACKUP_INVALID"):
                storage.restore_backup(first["backup_path"], str(dst), expect)
        with self.assertRaisesRegex(IntegrationError, "FILE_CHANGED"):
            storage.restore_backup(first["backup_path"], str(target), "f"*64)
        Path(first["backup_path"]).write_bytes(b"tampered")
        with self.assertRaisesRegex(IntegrationError,"BACKUP_INVALID"):
            storage.restore_backup(first["backup_path"], str(target),
                                   storage.digest(target.read_bytes()))
        self.assertEqual(target.read_bytes(), b"current synthetic bytes")
        self.assertEqual(other.read_bytes(), b"unrelated")

    def test_backup_receipt_canonicalizes_alias_before_matching(self):
        child = self.root / "nested"
        child.mkdir()
        target = self.root / "target.dat"
        target.write_bytes(b"synthetic original")
        alias = child / ".." / target.name
        first = storage.backup_file(alias)
        self.assertEqual(Path(first["original_path"]), target.resolve())
        target.write_bytes(b"synthetic replacement")
        self.assertEqual(len(storage.list_backups(str(target))), 1)
        storage.restore_backup(first["backup_path"], str(target),
                               storage.digest(target.read_bytes()))
        self.assertEqual(target.read_bytes(), b"synthetic original")
