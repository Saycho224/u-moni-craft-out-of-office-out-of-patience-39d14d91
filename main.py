"""Out of Office, Out of Patience — make.fun entry program.

Writes the one-line auto-reply from entry.txt to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt), then verifies
the written copy is byte-identical to the shipped entry.txt via sha256.

Python 3.13, standard library only. No network.
"""

import hashlib
import os
import sys
from pathlib import Path

ENTRY = Path(__file__).resolve().parent / "entry.txt"


def main() -> int:
    source = ENTRY.read_bytes()
    text = source.decode("utf-8")
    if not 1 <= len(text) <= 160:
        print(f"entry must be 1-160 characters, got {len(text)}", file=sys.stderr)
        return 1
    if not text.strip():
        print("entry must not be only white space", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("entry must be a single line", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_bytes(source)

    written = target.read_bytes()
    if written != source:
        print("written entry.txt differs from shipped entry.txt", file=sys.stderr)
        return 1
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(source).hexdigest():
        print("sha256 mismatch on written entry.txt", file=sys.stderr)
        return 1

    print(f"wrote {target} ({len(text)} chars, "
          f"sha256 {hashlib.sha256(source).hexdigest()})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
