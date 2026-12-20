"""Build a reproducible, ready-to-transfer SmartPlay download."""

import argparse
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from build_ce import GAMES, program_file, tokenize

ROOT = GAMES.parent
DOWNLOADS = ROOT / "downloads"
DESTINATION = DOWNLOADS / "TI-84-CE-Pack.zip"
PROGRAMS = ("CALCLAB", "DROPSTK", "KARENM", "PIXELRUN", "SMARTPLY", "TRIFUSE")


def expected_programs():
    for name in PROGRAMS:
        source = (GAMES / "ti-basic" / (name + ".txt")).read_text(encoding="utf-8")
        yield name + ".8xp", program_file(name, tokenize(name, source))


def archive_bytes():
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_STORED) as archive:
        files = [("START-HERE.txt", (DOWNLOADS / "START-HERE.txt").read_bytes())]
        files.extend(expected_programs())
        for name, data in files:
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the generated files without writing")
    options = parser.parse_args()
    # The individual program links and the ZIP must carry the same builds.
    for name, expected in expected_programs():
        path = GAMES / "ce" / name
        if not path.is_file() or path.read_bytes() != expected:
            raise SystemExit(f"{name} does not match its source. Run python3 games/tools/build_ce.py.")
    packed = archive_bytes()
    if options.check:
        if not DESTINATION.is_file() or DESTINATION.read_bytes() != packed:
            raise SystemExit("The ZIP is stale. Run python3 games/tools/package_ce.py.")
        print("Pack and individual programs match their sources.")
    else:
        DESTINATION.write_bytes(packed)
        print(f"Wrote {DESTINATION.relative_to(ROOT)} ({len(packed)} bytes).")


if __name__ == "__main__":
    main()
