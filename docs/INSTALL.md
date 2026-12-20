# Installing TI‑84 MODS

Target device: TI‑84 Plus CE with an English home-screen layout. The games use the CE's screen dimensions. The original TI‑84 Plus monochrome layout is outside this release's compatibility target.

## Full install

1. Download and unzip [TI-84-CE-Pack.zip](../downloads/TI-84-CE-Pack.zip). If you are viewing the ZIP on GitHub, choose **Download raw file**.
2. Back up important calculator variables. The games and tools use scalar letters, matrices A and B, lists L₁ through L₄, and Str1 as working storage.
3. Open [TI Connect CE](https://education.ti.com/en/products/computer-software/ti-connect-ce-sw) and connect the calculator by USB.
4. In **Calculator Explorer**, send the six `.8xp` files to RAM. The pack also contains a short text quick-start guide for your computer.
5. On the calculator, choose **PRGM → SMARTPLY**, then press **ENTER** to run it.

## Partial install or update

Send just the program you want and launch it directly from **PRGM**. Karen Mini's **Calculus Lab** shortcut also needs CALCLAB installed. SMARTPLY expects each of its menu targets to be installed. When updating an existing full install, use the newest files for both SMARTPLY and its menu targets.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| A program is missing from PRGM | Make sure you sent the extracted `.8xp` file to calculator RAM |
| A launcher entry gives an undefined-program error | Transfer the selected program or launch a program that is already installed |
| Calculus Lab gives an invalid result or domain error | Use Func mode, enter a real function in Y₁, and choose an interval inside its domain |
| A game appears cramped | Confirm the device is a Plus CE and uses the expected home-screen layout |
| Running a game changes a saved list or matrix | Restore your backed-up variables after exiting |

Once the launcher loads, use the [game guide](../games/README.md) or [study tool guide](STUDY_TOOLS.md) for controls. The [validation checklist](GAME_VALIDATION.md) covers first-run checks.
