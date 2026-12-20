# Calculator release checklist

The deterministic source harness and file-format tests run with the Python standard library. The following checks need a TI-84 Plus CE or a compatible emulator with a calculator ROM.

1. Use TI Connect CE to transfer all six programs. Confirm each appears under **PRGM**.
2. Run SMARTPLY and enter all three games. Confirm **CLEAR** returns you to the menu.
3. In Drop Stack, let a piece fall without touching the keypad. Try both walls, rotation, soft drop, hard drop, single and consecutive row clears, overflow, and replay.
4. In Tri Fuse, confirm three starting tiles. Try each arrow, a triple fusion, a blocked slide, a jammed board, and the 243 result. Check that replay clears the old board and score.
5. In Pixel Racer, dodge traffic with both arrow keys, check a pace increase, and confirm a collision restarts or exits correctly.
6. Run DROPSTK, TRIFUSE, and PIXELRUN directly from **PRGM** to verify they also exit cleanly without the menu.
7. Run KARENM and CALCLAB and follow the [study tool checks](STUDY_TOOLS.md#calculator-checks).
