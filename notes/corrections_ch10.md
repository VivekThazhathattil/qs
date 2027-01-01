# Corrections, chapter 10
- [20250103#1] "many orders of magnitude" -> factor 16 at Re=5e4, 28 at 1e5, ~180 at 1e6, ~1300 at 1e7 (Colebrook smooth); "laminar flow is unstable at high Re" -> Hagen-Poiseuille flow is linearly stable for all Re; transition is by finite-amplitude disturbances (threshold ~2000 up to 1e5 depending on disturbance level).
- [20250106#4] "Regions of turbulent flow need not be turbulent" was garbled -> turbulent flow domains contain irrotational regions bounded by the TNTI; vortex stretching absent in 2D.
- [20250103#3] "dissipation larger at small scales balances production" -> nu S(l)^2 grows to eps at l=eta (all dissipation at eta); energy flux through every inertial scale is eps.
- [20250106#10-12] ergodicity: stationarity is necessary, not sufficient (need decaying autocorrelation); added convergence rate Var = 2 T_I sigma^2/T.
- [20250108#21] "7 unknowns" -> 10 unknowns (3 U_i, P, 6 stresses) vs 4 equations; Fourier/linear example replaced (linear equations close because averaging commutes with linear operators).
- [20250108#23] "truly turbulent flow has no off-diagonal correlation; they come from coherent structures" -> wrong: isotropic turbulence has zero shear stress but any turbulence with mean shear must have <u'v'> != 0 (production -<u'v'>dU/dy >= 0); coherent structures are the spatial manifestation, not the cause.
- [20250110#25] "shear velocity U_s" -> velocity difference (shear/friction velocity means u_tau).
- [20250110#26] delta_omega = Omega_max |U_s| -> delta_omega = |U_s|/Omega_max; profile tanh(y/(2 delta_omega)) -> tanh(2y/delta_omega); Omega(y)=(U1-U2)/(4 delta_omega) sech^2 -> (DeltaU/delta_omega) sech^2(2y/delta_omega); "Omega = Omega_max/2 at y=+-delta_omega" -> |y|=0.44 delta_omega; added delta_{10-90}=1.0986 delta_omega.
- [20250113#29] condition "Re grows faster than delta/L^2" (dimensionally inconsistent) -> viscous/convective = L/(delta Re_delta) << 1.
- [20250113#30] "u_rms ~ Us delta/L" with both Reynolds-stress terms retained -> u_rms ~ Us (delta/L)^{1/2}; d<u'^2>/dx and dP/dx are O(delta/L) smaller and are dropped at leading order.
- [20250115#32] "V dU/dy ~ Us^2/delta" -> Us^2/x (still << U0 Us/x).
- [20250115#33] (U-U0)(dU/dx+dV/dy)=0 justified "since U=U0 outside" -> it is continuity everywhere; "V=0 outside the wake" -> V != 0 (entrainment), only V(U-U0) -> 0 is needed. Exponent notation (n,m) swapped between #32 and #33 in notes; unified.
- [20250115#34] garbled exponent table -> standard values: plane wake (-1/2,1/2), round wake (-2/3,1/3), mixing layer (0,1), plane jet (-1/2,1), round jet (-1,1); Re_delta ~ x^{n+m}; round wake Re_delta ~ x^{-1/3} (derived, not just quoted).
- [20250117#35] role-of-wall bullet dropped (out of scope); KH wavelength lambda ~ 7 delta_omega, omega_i ~ 0.19 Us/delta_omega (Michalke).
- [20250117#36] speculative statements on helical modes / "strong boundary layer dynamics" replaced by the TNTI / viscous-superlayer reading; (picture itself not visible to me).
- [20250117#38] "Wigner instability" -> Widnall; ring accumulation of circulation limited by the formation number L/d ~ 4.
- [20250117#39] added compressibility/density caveats of rocket plumes (Mach number, shocks).
- [20250117#41] "merging transition" at Re ~ 1e4 -> shear-layer merging (end of potential core, x~6d) happens at all Re; the Re~1e4 threshold is the mixing transition (Dimotakis). Authors' rationale not verified.
- [20250117#42] table column beta ("profile shape / spreading coefficient") -> B_u, the centreline decay constant in U_j/U_c=(x-x0)/(B_u d); added momentum-integral consistency check B_u S = (8 I_2)^{-1/2}.
- [20250120#43] sech^2 profile is the laminar plane-jet (Bickley) solution; round laminar/constant-nu_T jet is [1+(sqrt2-1) xi^2]^-2; turbulent round jet is closest to a Gaussian in the tails.
- [20250120#44] V/Uc described as positive hump -> 0: continuity gives V>0 for xi<1.34 and V<0 (inflow, V ~ -S I1 / xi) outside; derived formula V/Uc = S[xi f - (1/xi) int_0^xi s f ds].
- [20250120#47] entrainment attributed to jet-induced low pressure / adverse pressure gradients -> pressure drop is a consequence (Bernoulli, ~1e-4 rho Uc^2); entrainment is engulfment+nibbling at the TNTI; plunging-jet remarks removed (different problem).
- [20250120#48] "Spalding (1961), Q/Q0 = 0.32 x/D" -> Ricou & Spalding (1961): mdot_e/mdot_0 = 0.32 (x/d) (rho_a/rho_j)^{1/2}; density factor added and derived by dimensional analysis.
- Tag note: the source tag "(#31)" has no date; it sits between 20250113#30 and 20250115#32 and is labelled 20250113\#31.

- Verify pass: far-field round jet P(u<0)=4e-4 corresponds to I=0.3 only (Gaussian: 3e-5 at I=0.25); text now gives both values.

- more4 audit (ch10): triple-decomposition question said 87% of the long-time stress is coherent; theory gives 0.150/0.174 = 86% (simulation 87%) -> text now 86%. All other more4 constants (Gamma(1/3) integral, C2, eps from D_LL, model-spectrum and wire numbers, Uc formulas, jet J/J0=0.858, hot-wire bias) recomputed and confirmed.

## more5 audit (ch10)
- All more5 numbers recomputed (I=1.000, divergence check, box-filter test, E11/E22 constants); no errors found.
