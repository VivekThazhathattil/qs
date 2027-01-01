
## Audit of more4 questions (verify pass)
- more4-profile: erf growth rate at alpha*delta_w=1.4 is 0.1313 (text 0.132) -> 0.131; extreme ratio 0.179/0.131 = 1.37 (was 1.36).
- more4-norm: maximal Euclidean gain 625.3 occurs at t=69.3 (text 69.5).
- more4-methods: "factor 20-100 per 16 extra points" not matched by the table (13x for 24->32, 100x for 32->48, 480x for 48->64); softened to "of order 10^2".
- Recomputed and confirmed: frozen-eigenvalue example (trace, det, |x(16)|=2981=e^8, Floquet exponent mu(omega) by direct integration), Lyapunov P and kappa(P)=5002, G(w) table, Chebyshev/FD error table and c_ref (Orszag 0.23752649+0.00373967i), subcritical/supercritical normal-form numbers, Rayleigh peaks 0.1897/0.1915/0.1843 and locations 0.89/0.86/1.15, air example (300/s, 35 mm, 172 Hz vs 27 mm, 220 Hz).
- Figure QA more5: rayleigh left legend moved to lower right (overlapped the Omega_2=0 curve). All numbers (Rayleigh-Plateau, Saffman-Taylor, KS runs, Taylor-Couette table) confirmed by re-running the script.
