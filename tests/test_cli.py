"""Verify recorder-ndjson-recovery through its installed CLI."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path



def command(*args, expected=0, input=None, cwd=None):
    """Run the installed command and require the expected exit status."""
    result = subprocess.run(["recorder-ndjson-recovery", *args], input=input, text=True, cwd=cwd,
                            capture_output=True, timeout=12)
    if result.returncode != expected:
        raise AssertionError(f"status {result.returncode}: {result.stderr}")
    return result


class CommandTests(unittest.TestCase):
    """Exercise the external command and its resulting state."""


    def test_strict_and_recovery(self):
        """Compare ordered valid records, diagnostics and strict publication."""
        valid = '{"reading": 1}\n{"reading": 3}\n'
        broken = '{"reading": 1}\ncorrupt\n{"reading": 3}\n'
        for mode in ("strict", "recover"):
            self.assertEqual(command(mode, input=valid).stdout, valid)
        recovered = command("recover", input=broken)
        self.assertEqual(recovered.stdout, valid)
        self.assertIn("line 2:", recovered.stderr)
        strict = command("strict", input=broken, expected=2)
        self.assertEqual(strict.stdout, "")
        self.assertIn("line 2:", strict.stderr)
        print(recovered.stdout, recovered.stderr, sep="", end="")


if __name__ == "__main__":
    unittest.main()
