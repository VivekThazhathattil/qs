# Corrections ch29 (verification pass)
- Pao spectrum question: text said the dissipation integral equals eps "for C=1.5"; it equals eps for every C (the factor 3C/2 in the exponent cancels C). Reworded.
- Flatness question: "Re_lambda=120 (L/eta about 300)" contradicted the scales question (C_eps=0.5 gives L/eta=300 at Re_lambda about 290; the Pope model with L/eta=300 gives Re_lambda=106). Reworded to a range.
- Scales table: Re_lambda=60: Re_L=120 (was 123), L/eta=30 (was 31); Re_lambda=400: Re_L=5.3e3 (was 5.2e3), L/eta=525 (was 517), from Re_L=C_eps Re_lambda^2/15, L/eta=C_eps^(1/4) Re_L^(3/4).
- GOY result: compensated spectrum range 0.045-0.12 holds for shells 1-9 (shell 10 gives 0.027); text said 1-10.
- GOY data: notes/ch29_goy.npz stores Pi = 2x the flux (factor lambda=2 in fig29_goy.py); fig29_goy_plot.py divides by 2, text (0.0328, dissipation 0.0323) is consistent with the halved flux.
- notes/ch29_2d_decay.npz: run blew up (NaN from t about 30: E, Z NaN in 91 of 121 entries, w2 and w3 all NaN). Not used by any figure or text; left untouched, would need a rerun with smaller dt or hyperviscosity.

## Round-4 audit (more4- questions)
- more4-eps4: "exact ratio eps L_int/u'^3=0.69, u'^3/L_int=1.45 eps for this spectrum" was a property of the finite record (variance 9% low). Integrating the model correlation function gives L_int about 830 eta, ratio about 0.8, u'^3/L_int about 1.2 eps; text and table now give both (1.2-1.45).
- more4-mi: I=0.1 bit at r=780 eta (0.36 L), I=0.01 bit at r=1920 eta (0.88 L) (were 800/1940 from a coarse r grid; I(800)=0.094 already < 0.1).
- Confirmed by rerun: f(r) and I table, 1-bit distances 16/32/70/178, eps4 window values, Szego table, bits per sample, Burgers phase/KL tables, C1=0.49, C2=1.97.

## Round-5 audit (more5- questions)
- more5-slope: local slopes at r=0.01 recomputed: 0.501, 0.667, 0.999, 1.836, 1.997 (text had 0.545, 0.692, 1.005 for alpha=1.5, 5/3, 2); random-phase tolerance restated as about 10% (alpha=5/3) and 5% (alpha=3) (Gaussian-amplitude rerun gives max 9% and 4%; the "typically <1%" claim was dropped).
- Confirmed by recomputation: helicity algebra/bound/ABC values, 2D identities and table consistency (bound E0-E<=2 nu Z0 t, k-ratio 2.9, turnover 0.2), epsilon/pseudo-epsilon identity and 64^3 sub-box statistics (new random field: sd 0.119/0.043/0.013 vs 0.117/0.038/0.012).
