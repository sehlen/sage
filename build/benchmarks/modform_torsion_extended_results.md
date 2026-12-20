# Extended torsion-basis benchmark report

Implementation revision: `2e79bc10e6fa135db9cb9d5be90a83d9fce6be2d`.
No algorithm changes were made in the benchmark branch. All torsion computations disable fallback.
Full rational Gamma0 spaces, precision floor(k * index / 12) + 1 unless stated.
A returned basis is certified by exact rank at Sturm precision and the known dimension; external references compare exact rational RREF matrices, not just hashes.
Times are wall-clock seconds on GitHub Actions x86_64 Linux; single cold trials in each extended case, not asymptotic claims.

## Development build, Sage 11.0.rc1

[Run](https://github.com/sehlen/sage/actions/runs/50610812334). Both native entry points on compiled source revision; 150-second per-worker timeout including startup and check.
The [earlier release report](modform_torsion_results.md) has two repetitions per case.
 
| N | k | P | dim | Native | Torsion | Speedup | Exact agreement |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 6 | 48 | 49 | 49 | 72.743 | 0.241 | 302.2x | yes |
| 6 | 48 | 256 | 49 | 118.527 | 0.322 | 367.6x | yes |
| 6 | 120 | 121 | 121 | timeout | 1.194 | — | rank certified |
| 11 | 48 | 49 | 48 | 9.173 | 0.246 | 37.2x | yes |
| 11 | 96 | 97 | 96 | timeout | 0.824 | — | rank certified |
| 17 | 48 | 73 | 72 | 45.436 | 0.530 | 85.7x | yes |
| 23 | 48 | 97 | 95 | 144.187 | 0.725 | 198.9x | yes |
| 30 | 48 | 289 | 286 | timeout | 3.841 | — | rank certified |

## PARI/GP comparison

[Run](https://github.com/sehlen/sage/actions/runs/50621452171). Sage 10.10 plus exact fork modules. Prime 10007. Both timings include coefficient extraction; RREF check excluded. PARI stack initially set to 512 MiB; level 30 exceeds its 1 GiB maximum. 120-second worker timeout.

| N | k | P | dim | PARI | Torsion | Speedup | Exact agreement |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 6 | 48 | 256 | 49 | 0.342 | 0.251 | 1.4x | yes |
| 6 | 120 | 121 | 121 | 9.662 | 1.160 | 8.3x | yes |
| 11 | 96 | 97 | 96 | 10.644 | 0.867 | 12.3x | yes |
| 23 | 48 | 97 | 95 | 4.724 | 0.958 | 4.9x | yes |
| 30 | 48 | 289 | 286 | stack overflow | 4.578 | — | Sage weight-two reference |
| 31 | 48 | 129 | 127 | 11.378 | 1.286 | 8.8x | yes |
| 37 | 48 | 153 | 151 | 34.852 | 3.656 | 9.5x | yes |
| 59 | 24 | 121 | 116 | 4.732 | generator deficit | — | not applicable |
| 101 | 24 | 205 | 197 | 42.556 | generator deficit | — | not applicable |
| 127 | 12 | 129 | 119 | 1.902 | generator deficit | — | not applicable |

The independent level-30 Sage weight-two construction agreed exactly at precision 289; reference construction and RREF took 3.987 seconds. [Run](https://github.com/sehlen/sage/actions/runs/50621952872).

## Exact generator-span survey

All even weights 2–24 at twelve selected levels (144 spaces). Independently generated integer q-expansions using divisor sums, then computed graded product spans by rational pivot selection at Sturm precision. Modular pivots are accepted only if full dimension is reached; otherwise exact rational pivots establish the deficit. This measures algebraic coverage, not a random failure rate.

| N | First full k observed | Full / 12 | Rank at k=24 | dim at k=24 |
|---:|---:|---:|---:|---:|
| 6 | 2 | 12 | 25 | 25 |
| 11 | 8 | 9 | 24 | 24 |
| 17 | 12 | 7 | 36 | 36 |
| 23 | 16 | 5 | 47 | 47 |
| 30 | 4 | 11 | 142 | 142 |
| 31 | 18 | 4 | 63 | 63 |
| 37 | 22 | 2 | 75 | 75 |
| 43 | 22 | 2 | 86 | 86 |
| 59 | — | 0 | 105 | 116 |
| 71 | — | 0 | 105 | 139 |
| 101 | — | 0 | 105 | 197 |
| 127 | — | 0 | 105 | 247 |

52/144 full, 92/144 genuine deficits. For prime levels the five generator weights are 2,4,4,6,6; the unrestricted monomial count is the coefficient of t^k in 1/((1-t^2)(1-t^4)^2(1-t^6)^2). At k=24 there are only 105 monomials, whereas the dimension increases with level. A monomial-count preflight would avoid futile sampling, but relations may introduce further deficits (e.g. N=37,k=20: rank 60/dim 61 although 63 monomials are available). Need additional low-weight generators or fallback; increasing p alone cannot repair a proven exact deficit.

## 30-second budget stress tests

[Initial grid](https://github.com/sehlen/sage/actions/runs/50621705125), [frontier refinement](https://github.com/sehlen/sage/actions/runs/50621883423), [boundary grid](https://github.com/sehlen/sage/actions/runs/50622055878). Each uses a fresh process, Sage 10.10 plus unmodified fork modules, seed 19, auxiliary prime as listed. The 30-second process budget includes startup, computation, and independent exact rational rank/RREF check; reported algorithm time includes internal certification but excludes imports and external check. Timeouts are not claims of mathematical impossibility. Selection errors are not automatically genuine algebraic deficits.

17 certified, 19 timeouts, 5 selection errors among 41 parameter trials.

| N | k | auxiliary p | dim (if returned) | Algorithm s | Total process s | Result |
|---:|---:|---:|---:|---:|---:|:---|
| 1 | 600 | 1009 | 51 | 0.820 | 1.857 | certified |
| 1 | 1200 | 1009 | 101 | 6.296 | 7.387 | certified |
| 1 | 1800 | 1009 | 151 | 24.505 | 26.032 | certified |
| 1 | 2000 | 10007 | 167 | 22.309 | 23.614 | certified |
| 1 | 2400 | 10007 | — | — | 30 s limit | timeout |
| 1 | 6000 | 65521 | — | — | 30 s limit | timeout |
| 6 | 240 | 10007 | 241 | 9.210 | 10.170 | certified |
| 6 | 300 | 1009 | — | — | 30 s limit | timeout |
| 6 | 300 | 10007 | 301 | 23.457 | 24.764 | certified |
| 6 | 360 | 1009 | — | — | 30 s limit | timeout |
| 6 | 360 | 10007 | — | — | 30 s limit | timeout |
| 6 | 480 | 65521 | — | — | 30 s limit | timeout |
| 6 | 960 | 65521 | — | — | 30 s limit | timeout |
| 11 | 192 | 10007 | 192 | 4.710 | 5.700 | certified |
| 11 | 240 | 1009 | — | — | 14.133 | selection failed |
| 11 | 240 | 10007 | 240 | 9.575 | 11.335 | certified |
| 11 | 288 | 1009 | — | — | 30 s limit | timeout |
| 11 | 288 | 10007 | 288 | 22.237 | 23.638 | certified |
| 11 | 384 | 65521 | — | — | 30 s limit | timeout |
| 31 | 96 | 10007 | 255 | 9.318 | 10.509 | certified |
| 31 | 120 | 10007 | 319 | 11.967 | 13.169 | certified |
| 31 | 192 | 65521 | — | — | 30 s limit | timeout |
| 59 | 48 | 10007 | 236 | 3.490 | 4.451 | certified |
| 59 | 60 | 10007 | 296 | 8.556 | 9.863 | certified |
| 60 | 24 | 10007 | 282 | 3.542 | 4.634 | certified |
| 71 | 48 | 10007 | — | — | 29.389 | selection failed |
| 83 | 48 | 1009 | — | — | 21.131 | selection failed |
| 84 | 12 | 10007 | 182 | 2.575 | 3.634 | certified |
| 101 | 36 | 1009 | — | — | 28.743 | selection failed |
| 101 | 40 | 10007 | — | — | 30 s limit | timeout |
| 101 | 48 | 10007 | — | — | 30 s limit | timeout |
| 120 | 8 | 10007 | 176 | 3.139 | 4.275 | certified |
| 120 | 12 | 10007 | 272 | 26.016 | 27.291 | certified |
| 127 | 40 | 1009 | — | — | 24.410 | selection failed |
| 127 | 48 | 10007 | — | — | 30 s limit | timeout |
| 127 | 96 | 65521 | — | — | 30 s limit | timeout |
| 180 | 8 | 10007 | — | — | 30 s limit | timeout |
| 210 | 8 | 10007 | — | — | 30 s limit | timeout |
| 210 | 24 | 65521 | — | — | 30 s limit | timeout |
| 211 | 48 | 65521 | — | — | 30 s limit | timeout |
| 330 | 6 | 10007 | — | — | 30 s limit | timeout |

Highest successful tested weight: 2000 at level 1 (dim 167, 23.614 s total). Highest successful tested level: 120, weight 12 (dim 272, 27.291 s total). Largest successful dimension: 319 at level 31, weight 120 (13.169 s total). These are observed points, not globally maximal bounds. Level 1 has a much simpler classical graded-ring algorithm, so the high-weight level-1 result is a stress test rather than a competitiveness claim.

## Remaining upstream work

- Add a cheap generator-count preflight and extend generator family for large prime levels; keep verified fallback.
- Profile finite-field sample generation, graded selection and characteristic-zero certification separately; tune auxiliary prime.
- Measure warm-cache and alternate implementations separately; this does not prove an asymptotic advantage.
- Original development CI compiled successfully but failed before doctests because the installed Sage CLI rejected -t --long; repair and run regression tests before upstream submission.
