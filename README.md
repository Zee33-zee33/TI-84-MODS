# TI‑84 MODS

A collection of games and study tools for the **TI‑84 Plus CE**. The pack runs offline and includes editable TI‑BASIC source.

**[Download the complete calculator pack](https://github.com/Zee33-zee33/TI-84-MODS/raw/main/downloads/TI-84-CE-Pack.zip)** · [Individual programs](games/ce) · [Installation guide](docs/INSTALL.md)

## Catalog

| Program | Download | What it does |
| --- | --- | --- |
| SmartPlay | [SMARTPLY.8xp](games/ce/SMARTPLY.8xp) | Launch any installed program from one menu |
| Drop Stack | [DROPSTK.8xp](games/ce/DROPSTK.8xp) | Stack six shapes, clear rows, and keep up as gravity speeds up |
| Tri Fuse | [TRIFUSE.8xp](games/ce/TRIFUSE.8xp) | Slide and fuse triples on a 4×4 board to reach 243 |
| Pixel Racer | [PIXELRUN.8xp](games/ce/PIXELRUN.8xp) | Dodge traffic in three lanes as the road speeds up |
| Karen Mini | [KARENM.8xp](games/ce/KARENM.8xp) | Use an offline focus timer, unit conversions, study coaching, and physics notes |
| Calculus Lab | [CALCLAB.8xp](games/ce/CALCLAB.8xp) | Numerically solve equations in Y₁, find slopes and tangent lines, integrate, and locate stationary points |

For a full install, unzip the pack, send all six program files to calculator RAM using **TI Connect CE**, and run `SMARTPLY` from **PRGM**. With a partial install, open individual programs directly from **PRGM**.

## Documentation

- [Installation, updates, and troubleshooting](docs/INSTALL.md)
- [Game controls and rules](games/README.md)
- [Study tools and a worked calculus example](docs/STUDY_TOOLS.md)
- [Source checks and calculator validation checklist](docs/GAME_VALIDATION.md)
- [Change history](CHANGELOG.md)
- [Original wilderness gear notes](wilderness-survival/gear/README.md)

## Build from source

Use Python 3.10 or newer. The build uses the standard library.

```sh
python3 games/tools/build_ce.py
python3 games/tools/package_ce.py
python3 -m unittest discover -s games/tests -v
```

Program files live in `games/ce/` and source lives in `games/ti-basic/`. To check a checkout without changing its calculator files or ZIP, run `python3 games/tools/package_ce.py --check`.

The tests exercise gameplay, calculator file metadata, app routing, and the numerical tools using a deterministic source harness. The physical calculator checklist tracks the checks that remain.
