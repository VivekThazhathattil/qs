# Corrections ch23 (audit of more4 questions)
- Recomputed Henon box entropies (j>=4), local slopes 1.2, Lyapunov exponents (0.4209, -1.6248, sum ln b = -1.2040), Kaplan-Yorke 1.259, D2 = 1.21 (fit 0.004<r<0.07), OU mutual-information and conditional-entropy numbers (0.105, 1.23, 2.83, 4.48 bit; -2.44 bit; noise limits 2.83 and 1.26 bit): all confirmed, no text change.
- Not reproducible independently here: the lowest-resolution entropies H(j=1,2) (depend on the grid origin), and the FNN/Rosenstein tables (implementation specific, taken from the figure script).
- Figure QA: ch23_more3_pedelay had a clipped y-label and a literal "\%" in the legend; fixed in scripts/fig23_more3_all.py (other more3 figures regenerated identically, seeded).

- (more5 audit) ch23 more5: no numerical errors found. Fig ch23_more5_maxent: legend crossed the curve and vertical line; moved to headroom (ylim 0.38).
