
- ch32 (hot-wire/PIV design example): same U+(15)=14 error (5.6 m/s). Now U+~11, 4.4 m/s: wire bandwidth 8.8 kHz, low-pass 10 kHz, fs=25 kHz, 1.8e6 samples (3.6 MB), PIV displacement at y+=15 3.5 px.

## Round-4 audit (more4- questions)
- more4-chaos: lambda=0.058 is a single-trajectory finite-time fit; long-time Benettin exponent (4e4 time units, same scheme) is 0.049 (literature about 0.048 for L=22). Text now states this and that predictability time/bits per time scale accordingly.
- Confirmed by rerun: subpix table, Kalman table and bits, SPOD/DMD numbers, modified-wavenumber table (PPW), group/phase speeds at 4 ppw.

## Round-5 audit (more5- questions)
- more5-phase: total variance 0.629/rms 0.79/factor 2.63/87% were values of one finite record; analytic values 0.635/0.80/2.66/86%. Statistical-error explanation ("3 samples per bin not perfectly correlated") was wrong (effect ~1.5%); the 6-14% deficit was scatter of 40 records; a 400-record rerun gives 0.0558,0.0280,0.0144,0.0069 (4-8% below sigma_t/sqrt(Nc)).
- more5-cs: Candes-Romberg-Tao attribution removed (named from memory); bound m>~C mu^2 K log n stated as a standard compressed-sensing result, mu=sqrt(2) for the DCT verified (1.4142), m_90 values rechecked by OMP reruns (K=3,12,24 consistent), fit 1.58 K ln(n/K) - 2.2.
- Confirmed by recomputation: leakage table (ratios 2.35, 4.5e4, Hann 0.93-0.95), floor 1.19e-6, Welch table (K, nu, std, coverage 0.95, bias +34%/+6%/<4%), jitter attenuation formulas.
