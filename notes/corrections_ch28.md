# Corrections ch28 (round-4 audit, more4- questions)
- more4-rotframe: rim-slope angle at Omega=10 rad/s is atan(1.019)=45.5 deg (was 45.6); free-particle check error recomputed as 4e-13 with tight tolerances, text now says "better than 1e-9" instead of an unreproducible 4e-12.
- more4-thermalwind: thermal and lapse-rate terms at 10 km recomputed as 4.17 and 0.87 m/s per km (were 4.12 and 0.82); difference 3.30 unchanged.
- more4-waves: "only deep-water, capillary, Rossby, internal and inertial waves are dispersive" contradicted the derivation notes (internal/inertial omega is independent of |k|); reworded (anisotropic, c_g != c_p).
- Confirmed numerically: hydraulic-jump ratios/head loss/242 W/m, gas-analogy table, Stokes and Schiller-Naumann x95 table, wave table (omega, c_p, c_g), bucket/liquid-mirror numbers, thermal-wind 16.5/33.0 m/s.
- Figures: ch28_more4_rotframe (legend overlapped ticks, panel label on curve) fixed.
- more5-numbers: 'Ro=0.1 takes about ten rotation periods to move one length' was wrong (Ro=(1/f)/(L/U), so ten times 1/f = about 1.6 periods 2 pi/f); corrected. Figure QA: numbers legend moved to upper right (overlapped the Re lines). Sound, reflected shock (M_r=sqrt3, p5=15 p1), dam-break and Ro/Ek tables confirmed numerically.
