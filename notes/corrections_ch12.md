# Corrections, chapter 12
- [20250207#105] Reynolds-stress transport term written as +d/dxk(nu d<uiuj>/dxk + C_ijk) on RHS -> flux enters as -d/dxk T_kij (sign); pressure-strain lacked 1/rho.
- [20250207#106] "small-scale energy negligible?" answer conflated closure with intermittency -> rewritten: dissipation is small-scale dominated, quasi-normal closure fails (negative spectra), flatness >> 3.
- [20250207#109] top-hat nu_hat(eta)=nu0 (eta<=1), 0 outside is a poor model; Gaussian profile implies nu_hat=S(1-2^-eta^2)/(4 ln^2 2 eta^2); constant-nu_t (Schlichting) gives nu_hat=S/(2*4(sqrt2-1)) ~0.028 (notes' 0.025 same ballpark).
- [20250210#111] claim that nu_T "models dissipation of kinetic energy" -> nu_T drains mean flow energy (=production); dissipation is eps.
- [20250210#112] S=(2SijSij)^(1/2), Omega=(2OmegaijOmegaij)^(1/2): square roots missing in notes; "direction of largest gradient" statement is wrong (scalar invariants).
- [20250210#113] "external region: no turbulence because no velocity gradients" -> region outside BL is irrotational; proper wall-layer subdivision (sublayer/buffer/log/outer) added; Baldwin-Lomax is inner/outer layer inside the BL.
- [20250210#114] tr<uiuj>=m k with model-dependent m -> m=2 exactly.
- [20250210#115, #137] nu_T=l_m k^(1/2) lacks constant: nu_t=Cmu^(1/4) l k^(1/2); eps=Cmu^(3/4)k^(3/2)/l.
- [20250212#118] pressure Poisson equation lacked the rapid (mean shear) term and the mean subtraction; "velocity fluctuations decay exponentially vs pressure algebraically" is overstated (Biot-Savart: velocity also algebraic); eps vs pseudo-dissipation mixed up.
- [20250212#121] omega eq. destruction term sign wrong; omega=eps/k with nu_t=k/omega inconsistent (Cmu factor; Wilcox omega=eps/(beta* k)); "k-omega equivalent to k-eps" only with the cross-diffusion term 2nu_t/(sigma k) grad k.grad omega (derived).
- [20250214#130] SST: shear-stress limiter nu_t=a1 k/max(a1 omega, S F2) missing; k-eq not identical (blended sigma_k, limited P).
- [20250214#133] k-omega "automatically enforces realizability", "avoids singularity" (omega is singular at wall) and "works well for transitional flows" are wrong/overstated.
- [20250214#134] question about favourable gradient answered with adverse gradient and claimed k-eps better -> reversed: k-omega/SST better in APG; k-eps overpredicts shear stress, delays separation. Boussinesq in simple shear gives equal normal stresses (2k/3).
- [20250214#135] "production P_ij does not change total TKE, only redistributes" -> wrong: trace P_ii=2P; redistribution is the (traceless) pressure-strain term.
- [20250214#138] SA diffusion called "anisotropic" -> isotropic but non-conservative (cb2 term); working variable is nu_tilde with nu_t=nu_tilde f_v1; c_w1 derived from log law.
- [20250214#128] "For Pr=1 ... For Pr=1 they differ" typo -> Pr != 1.
- [20250217#139] unidentified "EAR cell" model; flagged, not guessed; secondary-flow explanation added (streamwise vorticity equation).
- [20250217#143] Taylor expansion correct (du/dt|0=-(A^2k/2)sin 2kx); added exact Fubini series with sign (-1)^(n+1) (verified numerically) and shock time 1/(Ak).

- Verify pass: standard k-eps round-jet spreading overprediction stated as 40% in one place and 25% in another; now "roughly 25-40%". Elder constant 0.067 vs kappa/6=0.068: "close to" not "equals".

- more4 audit (ch12): rotation question gave the growth window as upper edge 0.27 and decay for Omega/S >~ 0.3, which is not supported by the computation (lambda>0 at 0.25, <0 at 0.4; edge not resolved) -> now window ~ -0.05..0.3 and decay for >~ 0.4. Grid-convergence table, sensitivity table, quadratic-model fit and Burgers a-priori numbers recomputed and confirmed.

## more5 audit (ch12)
- Figure ch12_more5_favre: right-panel legend overlapped the red zero line; moved to upper left. No text errors found.
