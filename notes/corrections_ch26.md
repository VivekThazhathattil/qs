
## Verification pass
- Axisymmetric (Homann) stagnation point: f''(0)=1.3119 (recomputed 1.31194), text said 1.3120. Fixed.
- Hull example: c_f coefficient 0.0592 was inconsistent with delta=0.37x Re^-1/5 and the 0.0225 law used above it (gives 0.0576); text now 0.0576, c_f=9.5e-4, u_tau=0.17 m/s.

## Audit of more4 questions (verify pass)
- more4-profile-table: text said the parabola "has a kink at eta=1" and the linear profile "has no curvature"; actually the parabola satisfies g'(1)=0 but has g''(0)=-2 (violates the wall condition), and the linear profile has g'(1)=1 (kink at the edge). Corrected.
- Recomputed and confirmed: edge-velocity numbers (beta=1.7208, 1.49 cm/s, 1.49 mm, 4.25 mm, 2.1 mm), all profile-table entries, UWT/UHF Nusselt coefficients (0.2942, 0.4079, 0.646, 0.886, 1.572, 2.152; Pr^(1/3) limits 0.339/0.464), Jeffery-Hamel table (BVP), Reynolds-number conversion table (agrees within 0.1% rounding), worked examples.
- Figure QA more5: cf legend moved to upper right, march right panel legend moved clear of curves (xlim 0.3). All numbers (cf, spin, dh, march: Cf values, x_s 0.1210/0.1218, Thwaites 0.1231/0.1158) confirmed by re-running the script.
