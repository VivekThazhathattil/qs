# Corrections, chapter 14 (LES I: filtering, closure, SGS models)
- [20250312#199] first channel LES "24x24x24 grid" -> Deardorff (1970) used about 7e3 points (24x14x20, from memory, unchecked); the first LES was Smagorinsky (1963, meteorology); first DNS = Orszag & Patterson 1972 (32^3 periodic).
- [20250312#203] two-point moving average presented as a low-pass filter -> its transfer function cos(k dx) is negative for k dx in (pi/2, 3pi/2) (phase inversion, -1 at Nyquist): not a proper low-pass filter.
- [20250312#203/#236] Gaussian written as exp(-x^2/2 sigma^2) with transform exp(-k^2 sigma^2) (and unnormalised) -> transform is exp(-k^2 sigma^2/2); with variance Delta^2/12, G^hat = exp(-k^2 Delta^2/24).
- [20250312#204] "narrow Gaussian suppresses large scales / broad one captures fine scales" -> backwards: narrow kernel in x = broad G^hat = more small scales kept; wide kernel removes more.
- [20250314#206] eq. (56) written u_t + f(u) = 0 -> u_t + d f/dx = 0; also lost overbars (f(u-bar) vs filtered f(u)).
- [20250314#208] R = u.grad u - ubar.grad ubar -> needs overbar on first term; eddy-viscosity model nu u_xx -> conservative form d/dx(nu_e du/dx); claim "higher Re => smaller SGS energy fraction => better model" -> at fixed Delta/L the SGS energy fraction is Re-independent (tail ~ kc^{-2/3}); higher Re only widens the inertial range (universality, DNS cost grows).
- [20250314#209] 1-D Smagorinsky nu = C Delta |u_x| (dimension of velocity) -> nu = (Cs Delta)^2 |u_x|; "sink nu u u_xx" is only sign-definite after integration by parts (-nu u_x^2).
- [20250317#219,#220,#221] SGS model tau = +2 nu S -> tau^d = -2 nu_T S (sign); "-tau S negative-definite" -> dissipation Pi = -tau S >= 0 and enters the resolved-KE budget with a minus; "|S_ij| = S_ij S_ij" -> |S| = sqrt(2 S_ij S_ij); "tau_ij = nu S_ij S_ij" meaningless (that is the dissipation).
- [20250310#197] claim energy pile-up cause: correct in notes; added that truncated Galerkin systems conserve energy and thermalise (equipartition).
- [20250310#196] "E(k) depends on model" made precise: eddy viscosity gives Pi>=0 everywhere (no backscatter) and acts on all resolved k (no cusp).
- [20250317#222] streaks stated to be in the logarithmic layer -> they belong to viscous/buffer layer (y+ < ~40-50); log layer has hairpin packets, superstructures.
- [20250317#223] wall damping applied to nu_T directly -> Van Driest damps the length (nu_T carries f_d^2, giving y^2, not y^3); Piomelli form gives y^3; WALE y^3 checked numerically (slope 2.96).
- [20250319#232] "for k1 >> k2 sum creates even smaller scales driving energy into dissipation range" -> k1+k2 ~ k1, little transfer (non-local triad, sweeping); "sum = forward, difference = backscatter" oversimplified: each interaction creates both, direction set by phases.
- [20250319#229] similarity-model formula lacked coefficient/hat structure; clarified L_ij (Germano resolved stress) vs Leonard term, C_L ~ 1.
- [20250319#234] the grid-based (200^3/400^3/1000^3) story is not the Domaradzki-Saiki velocity-estimation model; presented separately, with real model described.
- [20250321#237] "only meaningful where G^hat(k)=0" -> G^hat(k) != 0; for a sharp filter the deconvolution is trivial (u* = u-bar).
- [20250321#235] Neumann series convergence condition stated (0 < G^hat < 2); Q_N G^hat = 1-(1-G^hat)^{N+1}; truncation bounds |Q_N| <= N+1 (so the "exp(k^2 sigma^2) blow-up" applies only to the exact inverse).
- [20250312#198] nu_T scaling with Delta made explicit: nu_T ~ 0.097 eps^{1/3} Delta^{4/3} (Lilly).
- [20250317#224] Germano identity written without the test-filter on tau; fixed: L_ij = T_ij - filt(tau_ij); added Lilly's least-squares formula and clipping.
- Numerics added (own computations): Lilly constant 0.173; 80% resolved energy needs kc L ~ 35 (Pope model spectrum); Burgers a-priori/a-posteriori numbers quoted in the text come from scripts/fig14_burgers.py.

- Verify pass: Lee & Moser year 2019 -> 2015 (Re_tau=5200 DNS).

## more5 audit (ch14)
- more5-fdt: sampling error of the ensemble energy is sqrt(2/M)=1% (not 1/sqrt(M)=0.7%) for M=2e4 Gaussian modes; corrected.
- more5-piv: "loses a third of the dissipation" at w=16 eta -> "more than a third" (table: 0.62 window only, 0.51 with differencing).
- Figures: ch14_more5_leonard left legend overlapped peaks; ylim raised to 0.75 and figure regenerated.
