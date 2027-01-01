"""Static dependency contract for the source-backed distributable, no package imports."""
import ast
from pathlib import Path
import re
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "cubase_mcp"
OWNED = ["cubase_mcp","cubasetools"]
MODULE_TO_DIST = {"win32api":"pywin32","win32gui":"pywin32","win32process":"pywin32","win32ui":"pywin32"}
DYNAMIC = ["python-rtmidi","tzdata"]


class PackagingContract(unittest.TestCase):
    def test_every_direct_runtime_import_has_declared_distribution(self):
        imports = set()
        for source in (ROOT / "src" / PACKAGE).rglob("*.py"):
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and not node.level and node.module:
                    imports.add(node.module.split(".")[0])
        external = imports - sys.stdlib_module_names - set(OWNED)
        target = {MODULE_TO_DIST.get(name, name) for name in external} | set(DYNAMIC)
        data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        deps = data["project"]["dependencies"]
        canonical = lambda name: re.sub(r"[-_.]+", "-", name).lower()
        declared = {canonical(re.split(r"[<>=!~;\\[]", dep, maxsplit=1)[0].strip()) for dep in deps}
        self.assertFalse({canonical(name) for name in target} - declared,
                         "Direct runtime imports must be declared even if development lock files include them.")
