"""Dependency-free offline smoke tests; no desktop, device, audio, or server actions.

Only the explicit test suite below is discovered. The MCP exception shim,
and test mocks are process-local and do not stand in for installed-runtime acceptance.
"""
from pathlib import Path
import sys
import types
import unittest


def main():
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root / "src"))
    for name in ("mcp", "mcp.server", "mcp.server.mcpserver",
                 "mcp.server.mcpserver.exceptions"):
        # Deliberately block external adapter imports in this dedicated process.
        sys.modules[name] = types.ModuleType(name)
    sys.modules["mcp.server.mcpserver.exceptions"].ToolError = RuntimeError
    from cubase_mcp import storage
    if Path(storage.__file__).resolve().parents[1] != root / "src":
        raise RuntimeError("Smoke test imported an unexpected checkout or installed package")
    suite = unittest.defaultTestLoader.discover(
        str(root / "tests"), pattern="test_storage_recovery.py"
    )
    packaging = unittest.defaultTestLoader.discover(
        str(root / "tests"), pattern="test_packaging_contract.py"
    )
    suite = unittest.TestSuite([suite, packaging])
    if suite.countTestCases() < 4:
        raise RuntimeError("Expected smoke tests were not discovered")
    print("OFFLINE_SMOKE: source checkout + explicit dependency shims; no real adapter I/O", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    raise SystemExit(main())
