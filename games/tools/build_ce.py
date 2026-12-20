"""Build the SmartPlay TI-BASIC program variables for a TI-84 Plus CE."""

import json
from pathlib import Path
import re
import struct

GAMES = Path(__file__).resolve().parents[1]
PROGRAM = re.compile(r"[A-Z][A-Z0-9]{0,7}")
TOKENS = {
    text: bytes.fromhex(code)
    for text, code in json.loads(Path(__file__).with_name("ce_tokens.json").read_text()).items()
}
LONGEST_FIRST = sorted(TOKENS, key=len, reverse=True)
MAGIC = b"**TI83F*\x1a\x0a\x13"


def tokenize(name, source):
    """Encode this project's TI-BASIC subset, retaining spaces inside strings."""
    header, *lines = source.splitlines()
    if not PROGRAM.fullmatch(name) or header != f"PROGRAM:{name}":
        raise ValueError(f"Program header must be PROGRAM:{name}")

    result = []
    for number, line in enumerate(lines, 2):
        if not line.startswith(":"):
            raise ValueError(f"{name}:{number}: missing display colon")

        payload = bytearray()
        quoted = False
        body = line[1:]
        while body:
            if body[0] == '"':
                quoted = not quoted
                token = '"'
            elif quoted:
                token = body[0]
            else:
                token = next((candidate for candidate in LONGEST_FIRST if body.startswith(candidate)), "")
            if token not in TOKENS:
                raise ValueError(f"{name}:{number}: unsupported token near {body!r}")
            payload.extend(TOKENS[token])
            body = body[len(token):]

        if quoted:
            raise ValueError(f"{name}:{number}: unterminated string")
        result.append(payload)
    return TOKENS["\n"].join(result)


def program_file(name, code):
    """Wrap tokens in one unprotected, unarchived TI program variable."""
    program = struct.pack("<H", len(code)) + code
    # Fill/Menu are in the 1.16-era token set. remainder() raises that
    # floor, and the timer tokens require the real-time-clock version flag.
    version = 0x06 if TOKENS["remainder("] in code else 0x03
    if TOKENS["startTmr"] in code or TOKENS["checkTmr("] in code:
        version |= 0x20
    meta = struct.pack("<HHB8sBBH", 13, len(program), 5, name.encode("ascii"), version, 0, len(program))
    entry = meta + program
    comment = b"SmartPlay TI-84 Plus CE".ljust(42, b"\0")
    return MAGIC + comment + struct.pack("<H", len(entry)) + entry + struct.pack("<H", sum(entry) & 0xffff)


def main():
    destination = GAMES / "ce"
    destination.mkdir(exist_ok=True)
    for path in sorted((GAMES / "ti-basic").glob("*.txt")):
        name = path.stem
        encoded = program_file(name, tokenize(name, path.read_text(encoding="utf-8")))
        (destination / f"{name}.8xp").write_bytes(encoded)
        print(f"{name}.8xp: {len(encoded)} bytes")


if __name__ == "__main__":
    main()
