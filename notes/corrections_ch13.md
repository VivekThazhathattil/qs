# Corrections, chapter 13 (notes pp. 514-558)
- [20250219#144] "u du/dx generates new frequencies", shock only mentioned qualitatively -> modes are wavenumbers; derived u_t, u_tt (3k appears at O(t^2)), exact Fubini series u=2A sum (-1)^(n+1) J_n(n sigma)/(n sigma) sin(nkx), shock time t_s=1/(kA) (verified numerically against characteristics).
- [20250219#146] "diffusion makes the spectrum occupy larger and larger wavenumber extents"; heat equation "molecular viscosity" -> diffusion only damps (factor exp(-nu k^2 t)) and narrows the spectrum; broadening comes from nonlinearity/sharp initial data; nu is diffusivity.
- [20250219#148] Rayleigh criterion stated as "instability <-> int p'q' dt > 0" -> positive Rayleigh index (volume and cycle integral) is necessary for acoustic energy gain, instability needs gain > acoustic losses; spring-mass analogy replaced by constraint-force (rigid pendulum tension) analogy; added Poisson equation for p.
- [20250221#151] "nu proportional to 1/Re ... viscous terms decay" -> only at fixed U,L; viscous terms are small relative to inertia at large scales but remain (singular perturbation, boundary layers, eta).
- [20250221#153] hypothesis conditions "l << l0" -> equilibrium range is l < l_EI ~ l0/6; first hypothesis = universality + local isotropy, depends on nu and eps.
- [20250221#154/#156] inertial/dissipation boundaries: added l_DI ~ 60 eta, l_EI ~ l0/6; "no structures below eta" -> field is smooth below eta, spectrum decays exponentially, not absent.
- [20250221#156] "large dissipation => large vorticity" -> only true on average in homogeneous turbulence (eps = nu <omega^2>), not pointwise; added exact omega_rms = 1/tau_eta.
- [20250226#163] lambda = sqrt(15 nu k/eps) -> lambda_g = sqrt(10 nu k/eps) (15 goes with u'^2, 15*(2/3)=10); lambda_f = sqrt(20 nu k/eps); "no production term" meaningless since lambda is derived from k and eps.
- [20250226#165] L = (1/2k) int E/kappa dkappa -> L11 = (3 pi /4k) int E/kappa dkappa (derived via E11(0)); notes' version off by 3pi/2. Added L11 ~ 0.43-0.45 k^(3/2)/eps (checked with model spectrum). Integrals int f(dr-vector) -> scalar dr.
- [20250303#168] Reynolds stress written Re_tau (clash with friction Reynolds number) -> <u_i' u_j'>; stationarity AND ergodicity AND homogeneity distinctions added.
- [20250303#175] "Taylor scale slightly larger than Kolmogorov (few tens eta)" -> lambda_g/eta = 15^(1/4) Re_lambda^(1/2) (=20 at Re_lambda=100, 62 at 1000); not a dissipative/eddy size; TNTI statement softened.
- [20250305#178] Taylor hypothesis condition: validity requires u'/U small (<~0.1-0.2) AND eddy lifetime >> l/U; local convection velocity; added relations L=U T, kappa1=2 pi f/U and error demo (random-sweeping model, labelled as model).
- [20250305#180] finite difference (30),(31): d2f/dr2 ~ +2[R(0)-R(dr)]/dr^2 (positive, un-normalised) -> f''(0) ~ -2[1-f(dr)]/dr^2 (negative); eq. (28)-(29) read lambda^2 = -2/f''(0); lambda_g=lambda_f/sqrt2 now proved from g=f+r f'/2.
- [20250305#177] "transverse decays faster" now explained kinematically: g=f+r f'/2, L22=L11/2.
- [20250305#183] eps=2 nu s_ij s_ij = nu (du_i/dx_j + du_j/dx_i)^2 -> = (nu/2)(...)^2 = nu <du_i/dx_j du_i/dx_j> (homogeneous). Also FT of du/dt -> du/dx.
- [20250305#184] power-law "derivation" presented as proof -> dimensional analysis only fixes exponents given the K2 assumption (E could contain f(kappa L, kappa eta)).
- [20250307#187] "difficulty ~ (L/delta)^d x rejection rate" (undefined) -> N_uniform=(L/delta)^d, N_adapt ~ (L/delta)(L/Delta)^(d-1); "stiffness" claim qualified (viscous limit only).
- [20250307#188] Table of grid points misaligned (flows/Re/points) -> Re=1e4,1e6,1e8: N^3 = 1e9, 10^13.5, 1e18; "supercomputers barely reach Re~1e6" -> HIT 12288^3 (Re_lambda~1300), channel Re_tau=5200 achieved; wall-bounded scalings (Choi-Moin).
- [20250307#189] Viscous time-step limit Delta t ~ Delta x^2 ~ Re^(-3/2), "viscous constraint dominates", steps ~ Re^(3/2), cost ~ Re^(15/4), "1e11 ops" -> in units l0,u0 the limit is Delta x^2 Re/2 ~ Re^(-1/2) (weaker than CFL ~ Re^(-3/4)); CFL binds; steps ~ Re^(3/4); cost ~ Re^3 (=1e18 point-updates at Re=1e6). Implicit wall-normal viscous treatment explained for channels.
- [20250307#190] "grad u = 0" for periodic DNS -> mean velocity gradient zero (fluctuations have gradients); infinitely-fast chemistry is a feature of early reacting-flow DNS, not DNS in general.
- [20250307#191] "FFT O(N log N) vs finite difference O(N^2)" -> FD derivative is O(N); the O(N^2) comparison is dense spectral matrix / direct convolution. Nonlinear convolution formula (kappa . u(p)) u(q) verified correct (since p . u(p)=0). Forcing formula given explicitly.
- [20250310#194] RANS duct/compressor anecdote kept as reported by the notes; flagged as not independently verified; added general failure classes.
- [20250310#195] "Pi(kc)=int_kc^inf T>0" kept (correct: Pi=-int_0^kc T); "backscatter ~10-20 % of forward, caused by vortex stretching, table by E_sgs/E_res" -> heuristic/unsupported: locally negative SGS dissipation at a sizeable fraction (~1/3) of points, net forward; "universal range kappa >> kc but << kappa_eta" -> must be 1/l_EI << kappa << 1/l_DI with the cut-off inside it.

- Verify pass: Lee & Moser DNS at Re_tau=5200 is the 2015 JFM paper (2019 is a follow-up budget paper); year changed.

- more4-box (audit): design with L_u=1.5 m (k^{3/2}/eps=2.76 m) in a 2pi box: recomputed with the model spectrum, energy at kappa<1 is 14.7%, not 14%; text changed to 15%. Other more4 numbers (gauss, expcorr, slope, e11, box tables) reproduced by the figure scripts.

## more5 audit (ch13)
- more5-2d: "enstrophy is lost nearly 10 times faster than energy" was loose (Z/Z0=0.099 vs E/E0=0.73); reworded to the actual numbers.
