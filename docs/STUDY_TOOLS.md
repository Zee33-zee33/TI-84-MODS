# SmartPlay study tools

Both tools run offline on a TI-84 Plus CE. Transfer [KARENM.8xp](../games/ce/KARENM.8xp) and [CALCLAB.8xp](../games/ce/CALCLAB.8xp) in TI Connect CE. Run them directly from **PRGM**, or transfer the current [SMARTPLY.8xp](../games/ce/SMARTPLY.8xp) to use its menu. Study Mini's **Calculus Lab** menu entry needs CALCLAB installed. Both programs use single-letter calculator variables as working storage, including `X` for calculus calls.

## Study Mini

Study Mini is a menu-driven offline study utility, not an AI model or an interface to a private assistant. The KARENM program filename is retained for compatibility. Its focus timer accepts 1–120 whole minutes. **ENTER** pauses or resumes the timer. **CLEAR** returns to the menu and clears that session's countdown. Conversions cover mph and km/h, feet and meters, and Fahrenheit and Celsius in both directions. Study Coach presents steps for getting unstuck, practicing an exam, or reviewing an error. Physics Notes gives motion, force, and energy references.

## Calculus Lab

In **Func** mode, enter your function in `Y₁` from the **Y=** screen. Use `X` as its independent variable. Run **CALCLAB** and select an operation.

| Operation | What to enter | What it returns for Y₁ = X² |
| --- | --- | --- |
| Solve Y1=K | Target K and an interval bracketing the solution | For K=2 on [1,2], x ≈ 1.414213562 and a small residual |
| Derivative | X coordinate | At x=3, slope ≈ 6 |
| Definite integral | Starting and ending X | From 0 to 2, signed integral ≈ 2.666666667; average value ≈ 1.333333333; secant slope = 2 |
| Tangent line | X coordinate | At x=3, y ≈ 6x−9 |
| Stationary point | Bounds bracketing a sign change in Y₁′ | On [−1,1], x ≈ 0 and Y₁(x) ≈ 0 |

The root search uses bisection on a bracket. If the residual stays above 10⁻⁷, CALCLAB warns and displays the candidate. Choose separate bounds when the endpoints do not bracket a sign change. A root or stationary point with no sign change may be skipped. Limits, exact symbolic antiderivatives, derivative expressions, and proof of root existence are outside this numerical model. Discontinuities, domain errors, and sharp corners need separate checks.

For derivative and integration behavior, see the [TI-84 Plus CE guide](https://education.ti.com/en/guidebook/details/en/0E32ECD55D084B2EAE7632510BC25FC0/TI-84-Plus-CE).

## Calculator checks

1. Change `Y₁` to `X²` and run the five operations above. Repeat the integral with reversed limits and check the sign.
2. Solve `Y₁=2` with an interval that excludes both roots and check the bracket warning.
3. Start a one-minute focus timer. Pause, wait, resume, then check that elapsed paused time is excluded. Check **CLEAR** returns to Study Mini.
4. Convert 212 °F to 100 °C and 100 mph to 160.9344 km/h.
5. Start each tool directly, through SMARTPLY, and open CALCLAB from KARENM. Confirm each returns to its caller when exited.
