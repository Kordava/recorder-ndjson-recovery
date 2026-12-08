"""Read strict or recoverable newline-delimited field recorder objects."""
import argparse
import json
import shutil
import sys
import tempfile


def reject_constant(token):
    """Reject non-JSON numeric constants supported by Python's decoder."""
    raise ValueError(f"invalid JSON constant {token}")


def process(stream, output, recover):
    """Validate each physical input line and preserve the order of decoded records."""
    for number, line in enumerate(stream, 1):
        try:
            row = json.loads(line.decode("utf-8"), parse_constant=reject_constant)
            if not isinstance(row, dict):
                raise ValueError("expected an object")
        except (ValueError, UnicodeError) as error:
            print(f"line {number}: {error}", file=sys.stderr)
            if not recover:
                return 2
            continue
        print(json.dumps(row, ensure_ascii=False), file=output)
    return 0


def main():
    """Validate or recover an NDJSON stream read from stdin."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["strict", "recover"])
    if parser.parse_args().mode == "recover":
        return process(sys.stdin.buffer, sys.stdout, True)
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as staged:
        status = process(sys.stdin.buffer, staged, False)
        if status == 0:
            staged.seek(0)
            shutil.copyfileobj(staged, sys.stdout)
        return status
