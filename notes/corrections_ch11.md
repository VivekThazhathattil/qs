# Corrections, chapter 11
- [20250120#50] "mean KE flux decays due to conversion into internal energy" -> mean KE is transferred to TKE by production P=-<u'v'>dU/dr, then dissipated by eps; direct mean-flow dissipation is O(1/Re). Also J=const holds for mean momentum only to ~10% (normal stresses/pressure contribute to the exactly conserved flux); worked example gives J/J0=0.86 with B=5.8,S=0.094 (Gaussian profile).
- [20250120#53] "Width b << Length L" -> b >> h and L >> h.
- [20250120#54] centreline velocity U0=U(y=0) -> U(y=delta) (wall at y=0).
- [20250120#55] laminar/turbulent thresholds quoted without definition of Re -> distinguish linear-stability value (Re=U0*delta/nu=5772) from subcritical transition (~1300-3000, convention dependent; could not verify which convention the notes use).
- [20250120#56] "<v'v'>=0 in wall-normal direction" -> <v'^2> nonzero in interior, zero only at wall (~y^4); dP/dx independent of y follows.
- [20250122#60] laminar channel u=(1/2mu)(dP/dx)(h^2-z^2) -> sign: u=-(1/2mu)(dP/dx)(h^2-z^2) (dP/dx<0); h is half height here but h=2delta elsewhere.
- [20250122#66] only "u'=0 hence u'v'=0" -> continuity gives v'~y^2, u'~y, so <u'v'>~y^3.
- [20250122#68] explanation of steep turbulent wall gradient was backwards/confused -> gradient is steep because the flat turbulent core forces the whole velocity drop into a thin layer; tau_w=rho u_tau^2 >> laminar 3 mu U_b/delta.
- [20250122#69] "viscous sublayer is where viscosity and turbulence compete" -> buffer layer (5<y+<30); the sublayer is viscous-dominated.
- [20250122#71] "u+=y+ follows from dimensional analysis" -> dimensional analysis gives only u+=f(y+); the linear form needs the constant-stress argument (Reynolds stress ~y^3).
- [20250122#74] reason for thinning of sublayer -> u_tau ~ U_b^{7/8} (Cf~Re^-1/4); delta_nu/delta=1/Re_tau ~ Re_b^{-7/8}.
- [20250122#76] Lie-group derivation "proves"/"exact solution" -> log law is an invariant solution under scaling+translation (Oberlack); kappa not fixed; not a proof.
- [20250122#77] tau_w=delta dP/dx and u_tau=sqrt(delta/rho dP/dx) -> missing minus sign: tau_w=-delta dP/dx.
- [20250124#78] matching relation garbled -> U0+ = (1/kappa) ln Re_tau + B + A; U0+ values tabulated.
- [20250127#79] "turbulence does not reduce gradients in free shear flows" -> it does (spreading, centreline decay); free shear flows differ by having one length scale and self-similarity.
- [20250127#80] "profile has constant dependence on viscosity" -> U+ depends only on y+ (inner scaling).
- [20250127#82] "max u/u_tau in [20,25], plateau in outer region" -> maximum at centreline/edge, U0+=ln(Re_tau)/kappa+B+A grows logarithmically (18 at Re_tau=180, 26 at 5200); no plateau.
- [20250127#83] "inner region strongly Re dependent" -> only when plotted vs y/delta; universal vs y+.
- [20250127#84] pipe Re defined with R vs D; kappa=0.436,B=6.13 attributed to Zagarola-Smits, later fit kappa=0.421 (McKeon) noted.
- [20250127#85] Prandtl law: stated sqrt(f) Re clearly; derived from log law (coefficient 2 <-> kappa=0.407); numeric values 0.0309, 0.0180, 0.0116 at Re=1e4,1e5,1e6 verified; Newton derivative given.
- [20250127#86] "delta* = mass flow deficit" -> volume-flux deficit (incompressible); added H, Blasius values delta*=1.721, theta=0.664, H=2.59 (computed), 1/7-power H=1.29.
- [20250203#87] table "laminar: slow dissipation" -> not generally true; absence of cascade.
- [20250203#89] tr(tau^R)=-2 rho k; added positive semi-definiteness (realizability) which the notes omit; second invariant written as 1/2[(tr)^2-tr(.^2)].
- [20250203#90] "<u_iu_j>=0 for i=j" -> i != j; "u'^2=v'^2 in shear flows" -> not equal.
- [20250203#91] Boussinesq written with signs of rho<u_iu_j> for tau=-rho<u_iu_j> -> tau_ij=-(2/3)rho k delta_ij + 2 rho nu_T S_ij.
- [20250203#95] P~=P+(2/3)k dimensionally inconsistent -> P+(2/3)rho k (or kinematic pressure).
- [20250203#98] b_ij ~ -nu_t(dU_i/dx_j+dU_j/dx_i) -> b_ij=-(nu_T/2k)(...)=-(nu_T/k)S_ij (dimensionless); nu_t needs constant C_mu.
- [20250203#100] rho DE/Dt + rho div T inconsistent -> DE/Dt + div T = -2 nu S_ij S_ij with E per unit mass.
- [20250205#101] sign of pressure work in T: -U_iP/rho -> +U_iP/rho; third term of T is viscous transport, not dissipation; mean-KE equation separated from total-energy equation. Channel integral: int(P+eps_bar)dy = u_tau^2 U_b; direct mean-flow dissipation share in model 0.58/0.51/0.37 at Re_tau=180/395/5200.
- [20250205#102] derivation left as "..." in notes -> done in full; T' written explicitly.
- [20250205#103] "mean-flow dissipation much smaller than fluctuating" -> true locally away from walls; integrated over wall flows it is 40-50% at moderate Re_tau.
- [20250205#104] isotropic part contributes nothing because S_ii=0 (incompressibility); stated reason added.
- Figures: jet <u'v'>/Uc^2 computed from similarity (peak 0.020 at xi=0.7); jet normal stresses and Lumley log-layer point are schematic/approximate; all wall-flow profiles are mixing-length model curves (not DNS).
- [20250127#82] U0+ at Re_tau=1e5 was quoted as ~30; kappa^-1 ln Re_tau + B + A gives 33.6 (~34). Fixed.

- more4 audit (ch11): Stokes-layer question said the layer is y+ <~ 15 "say three delta_s+" for T+=100; 3*5.6 = 17 -> now 17. Couette, heat (Theta+, St ratio, Pr crossing 1.16), Stokes, entrance, Stein-lemma numbers recomputed and confirmed.

## more5 audit (ch11)
- Spalding table, u'v' peak table, mutual-information values recomputed and confirmed; no errors found.
