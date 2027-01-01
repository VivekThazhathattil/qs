
## Verification pass (memory-quoted constants)
- Vogel water fit at 20 C: text said 0.9993e-3 Pa s, recomputed 1.00e-3 (1.0017e-3 at 293.15 K). Fixed.
- Sutherland accuracy for air: claimed 1%, textbook figure is about 2% (170-1900 K). Fixed.
- Air viscosity change at 11 km: -22% -> -21% (recomputed -21.5%).

## Audit of more4 questions (verify pass)
- more4-exact-table: "f Re = 96 with D_h=2h is 24 with h" was wrong (Darcy f unchanged, Re_h = Re/2) -> 48. Also "more parabolic profile gives larger <u^3>" contradicted the table (Couette 2 > plane Poiseuille 1.54) -> tied to u_max/U_b.
- more4-entropy-diffusion: D(t=0.1 s) recomputed exactly as 0.011 bits (was 0.0126, from the nearest log-grid time); h(10 s) = -5.75 bits (was -5.73). Other numbers (0.25, 8.5e-4, 2e-5 bits, dh/dt = nu J = 0.42862 nats/s) confirmed.
- more4-capillary figure: y-label clipped, shortened. All text numbers (407, 16.2, 423.6, 831.1, 4.0%) confirmed.
- Figure QA: ch24_more4_capillary y-label clipped; shortened to "error in mu (%)" (caption unchanged, still correct).
- more5-startup: half-time to u_c=u_inf/2 was 7.5 s, recomputed from the series 7.34 s -> 7.3 s; u_c/(Gt/rho) at 1 s is 0.9999 (was 1.0000). All other more5 numbers (bucket, KL, annulus, t99=46.98 s) confirmed by recomputation.
