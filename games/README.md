# SmartPlay for TI-84 Plus CE

Download the calculator files you want by opening each link and choosing **Download raw file**.

| Program | What it does |
| --- | --- |
| [SMARTPLY.8xp](ce/SMARTPLY.8xp) | Opens the game and tool menu when the linked programs are installed |
| [DROPSTK.8xp](ce/DROPSTK.8xp) | Stack six shapes, clear solid rows, and score bonus points for multiple rows at once |
| [TRIFUSE.8xp](ce/TRIFUSE.8xp) | Slide a 4×4 grid and fuse triples until you reach 243 |
| [PIXELRUN.8xp](ce/PIXELRUN.8xp) | Dodge traffic in a three-lane endless racer |
| [KARENM.8xp](ce/KARENM.8xp) | Offline study assistant, focus timer, converters, and physics notes |
| [CALCLAB.8xp](ce/CALCLAB.8xp) | Numerical root solving, derivatives, integrals, tangent lines, and stationary points |

## Transfer and play

1. In [TI Connect CE](https://education.ti.com/en/products/computer-software/ti-connect-ce-sw), connect the calculator by USB and open **Calculator Explorer**.
2. Send the `.8xp` files to the calculator's RAM. Install all six for the full menu, or just `KARENM` and `CALCLAB` for the study tools.
3. Select `SMARTPLY` under **PRGM**, press **ENTER** to paste the command, then **ENTER** to run it. Each game and tool can also be launched independently.

This release targets the English TI-84 Plus CE home-screen layout. Save any existing calculator data in matrices `[A]` and `[B]`, lists `L₁` through `L₄`, `Str1`, and letter variables before playing because the games use these storage slots.

## Drop Stack

| Key | Action |
| --- | --- |
| Left / Right | Shift the active piece |
| Up | Rotate clockwise when the new shape fits |
| Down | Step down one row |
| ENTER | Hard drop |
| CLEAR | Exit or return to the launcher |

Place dominoes, three-cell pieces, and four-cell pieces inside an 8×8 well. Every filled row disappears and the rows above it fall. The score adds the number of cells placed plus 40 times the square of the number of rows cleared together. Gravity speeds up after 4 and 9 cleared rows. On overflow, press **ENTER** to replay or **CLEAR** to exit.

## Tri Fuse

Use the arrow keys to push every tile toward the chosen edge. Three equal adjacent tiles fuse into one tile worth triple the value. A tile can fuse once per move. For example, sliding `1 1 1 1` left produces `3 1 . .` before a new tile appears. Moves that leave the board unchanged add no tile. Scoring adds the value of each newly fused tile. Reach **243** to win. A filled board ends the round when it has no horizontal or vertical triple. At the result screen, **ENTER** starts a new round and **CLEAR** exits.

## Pixel Racer

Use **Left** and **Right** to dodge approaching cars. Each road segment survived adds one to your distance score. The road speeds up at 9, and traffic gets denser at 18. A collision ends the run. The game keeps your best score until you exit. Press **ENTER** to replay or **CLEAR** to exit.

This TI-BASIC edition uses the CE's home-screen grid as a monochrome road display.

## Study tools

[Read the Study Mini and Calculus Lab guide](../docs/STUDY_TOOLS.md) for controls, worked examples, and numerical model limitations.

## Build and test

The editable TI-BASIC files are in [ti-basic](ti-basic). The leading colons represent the calculator editor's line prompts.

```sh
python3 games/tools/build_ce.py
python3 -m unittest discover -s games/tests -v
```

The tests execute the source statements with deterministic keys, clock readings, random draws, and test functions. They also validate the shipped calculator file headers, entry lengths, token bodies, and checksums. Physical calculator and TI Connect CE testing remains pending. See the [release checklist](../docs/GAME_VALIDATION.md) for the on-device pass.

The token assignments are based on the [TI Toolkit token reference](https://github.com/TI-Toolkit/tokens/blob/main/8X.xml). Game input and transfer instructions follow the [TI Programming Guide](https://education.ti.com/-/media/7523341E47ED4EDF9D1033669E3C3966) and [TI Connect CE guide](https://education.ti.com/-/media/3C0C5261C81B4DF8AAD6D2389C32CA08).
