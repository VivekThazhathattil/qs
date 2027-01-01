# Corrections, chapter 15
- [20250322#252] FD2 "accurate up to ~1/3 Nyquist" -> 1% error only below 0.08 k_Nyq, 5% below 0.18 k_Nyq (1/3 Nyquist gives 17% error in the derivative).
- [20250322#254] 4th-order Pade coefficients beta_{-1}=+3/4h, beta_{+1}=-3/4h (and matrix B) have the wrong sign -> beta_{-1}=-3/4h, beta_{+1}=+3/4h (the scheme as written gives -f'). Also alpha=1/4 is 4th order (tridiagonal), not "spectral-like"; 6th order needs alpha=1/3, a=14/9, b=1/9.
- [20250322#251] "k_mod = k" listed as property of FD schemes -> it holds only for the exact/spectral derivative; the error shows as dispersion (Re) and dissipation (Im).
- [20250322#245] "u*_{n+1}=Q G u*_{n+1}" stated as equality -> only QG ~ I; (I-QG)u* is the implicit SGS model.
- [20250322#243] ADM regularisation term "+(1/X)(I-G)u" -> must be a sink, -chi (I - Q G) u (Stolz-Adams relaxation); sign and operator were wrong.
- [20250322#246] Implicit schemes "stable because the solve introduces damping" -> only L-stable schemes (backward Euler, BDF2) damp; Crank-Nicolson is A-stable but neutral; implicit stability is for linear problems; first-order implicit steps destroy resolved turbulence in LES.
- [20250322#247] Answer confused explicit/implicit time integration with explicit/implicit (grid) filtering; SGS force enters as -d_j tau_ij, not "+tau".
- [20250324#263] Smagorinsky constant: notes say fixed C_s may fit channel but fail HIT -> C_s~0.17 is derived for HIT (Lilly); channel needs ~0.065-0.1 plus wall damping. |S| = sqrt(2 S_ij S_ij) (root lost).
- [20250324#262,264] Dynamic model / cusp: added exact Germano identity, Lilly least squares; cusp constant 34.5 (Chollet-Lesieur).
- [20250324#273] "Plotted" curve explanation: curving-away is spreading deficit due to resolution loss / sponge / confinement (not a physical feature); figure is model illustration only.
- [20250324#270] B_u: relation to spreading rate derived, B_u=0.589/S (Gaussian profile): 5.9 <-> S=0.1.
- [20250326#275] Irrelevant steady-state / d2/dx2=0 argument removed; convective BC needs outflow (U_c>0), no backflow.
- [20250326#276] Convective BC is NOT non-reflecting for acoustics: R=(U_c-c)/(U_c+c) (82% at U_c/c=0.1); characteristic (NSCBC) conditions needed.
- [20250326#277] "large du/dx near walls" -> dU/dy; added k, eps, omega from Ti, l; nu_T=nu at inflow corresponds to Ti ~0.1%.
- [20250326#278] "turbulent boundary layer with/without FST" -> laminar BL; added bypass-transition correlations (Abu-Ghannam-Shaw, Mayle).
- [20250326#288] "u'v' ~ -nu dU/dy" is wrong in all regions -> total stress nu dU/dy - u'v' = u_tau^2 (1-y/h); sublayer viscous, log layer Reynolds.
- [20250328#292] Dx+=50, Dz+=15, Dy+=1 are wall-resolved LES values, not DNS (DNS ~10, 5, <1).
- [20250328#294] "u_rms+ ~ 2.5 constant in log layer" -> not constant (attached eddies: B1 - A1 ln(y/delta)); near-wall u_rms+ ~ 0.4 y+ (not y+); E~S^2 k^-3 is not the accepted shear-range law (k^-1, k^-7/3).
- [20250328#297] "spanwise spacing roughly the same as DNS" -> LES dz+ 15-30 vs DNS ~5.
- [20250328#299] Self-contradictory sentence "RANS shows separation like DNS/LES... but may not separate" resolved: RANS may miss/misplace separation.
- [20250328#300] Separation criterion "dU/dy=0 when dP/dx > 3 rho nu^2 d^3Ue/dx^3/U" not reproducible (garbled); replaced by wall relation nu U_yy = (1/rho) dP/dx and Falkner-Skan beta_sep=-0.1988 (verified numerically) + Goldstein singularity.
- [20250328#301] "RANS over the separation region as well" contradicts the example; RANS in attached regions, LES in separated region. Added DES -> Smagorinsky constant 0.094 derivation.
- [20250328#303] Damkohler regimes mis-assigned; "Delta ~ 5 delta_L" -> thickened flame F delta_L ~ 5 Delta; omega_t = omega/F (not F omega/F).
- [20250324#269] No data/figure in notes; reproduced diagnostic with forced Burgers turbulence (labelled as such).
- [20250324#266,268,271,272,274,267] "Plotted" items rebuilt: model/analytic figures; no original data used.
- Q20250321#240: the 2nd-order central derivative of e^{sin x} on 128 points has a maximum error of about 2e-3 (computed), not ~1e-4 as stated; text corrected.
- Q20250328#297: the streamwise-times-spanwise point saving of wall-resolved LES over DNS is about 15-60x for the quoted spacings (dx+ 50-100 vs 10, dz+ 15-30 vs 5), not 10-20x; text corrected.

- more4-peclet (audit): with Smagorinsky viscosity 1e-4 (plus molecular 1.5e-5) the cell Peclet number ch/nu_eff is 0.02/1.15e-4 = 174, not 150; text now says about 170.
- more4-thermal (audit): cubic invariant of the truncated Burgers run, max |<u^3>| over t<=200 s, recomputed: 1.1e-6 (text said 1e-7); text now says below 2e-6. Figure panel (b) now plots [E(t)/E(0)-1]x1e5 (previous axis had an unreadable +1 offset); caption range statement updated below.

## more5 audit (ch15)
- more5-poisson: timings re-measured when the figure was regenerated (N=32/64/128/192: 2.2 ms, 14 ms, 0.14 s, 0.50 s; 52-70 ns per point); text updated (was 2.6 ms, 0.15 s, 0.56 s, 54-79 ns). Tick labels of the left panel made legible.
- Figures: ch15_more5_lund legend font enlarged (exponent glyph legible).
