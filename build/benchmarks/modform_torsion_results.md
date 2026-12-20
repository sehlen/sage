# Native Sage versus torsion-evaluation Fourier bases

Implementation revision: `2e79bc10e6fa135db9cb9d5be90a83d9fce6be2d` (unmodified Python modules).
Run: https://github.com/sehlen/sage/actions/runs/50610812334

Release-overlay results use Sage 10.10 (x86_64 Linux) with the three fork modules
loaded from the checkout; no reimplementation. The development-build job
compiles the same revision and benchmarks the public method directly.

Two cold independent processes per backend, alternating order; median wall
time includes space construction and basis computation, excludes imports and
external RREF check. Auxiliary prime 10007; seed 19; no fallback. Requested
precision is Sturm bound + 1 or the specified higher precision. A 150-second
worker timeout includes process startup and external verification; no completed
native timing was emitted for timed-out cases.

| N | k | precision | dimension | native (s) | torsion (s) | speedup | exact native agreement |
|---:|---:|---:|---:|---:|---:|---:|:---|
| 6 | 48 | 49 | 49 | 93.651 | 0.403 | 232.3x | byte-for-byte RREF, 2/2 |
| 6 | 48 | 256 | 49 | timeout | 0.482 | — | rank certified; native timeout |
| 6 | 120 | 121 | 121 | timeout | 1.274 | — | rank certified; native timeout |
| 11 | 48 | 49 | 48 | 12.421 | 0.387 | 32.1x | byte-for-byte RREF, 2/2 |
| 11 | 96 | 97 | 96 | timeout | 1.151 | — | rank certified; native timeout |
| 17 | 48 | 73 | 72 | 57.487 | 0.911 | 63.1x | byte-for-byte RREF, 2/2 |
| 23 | 48 | 97 | 95 | timeout | 0.936 | — | rank certified; native timeout |
| 30 | 48 | 289 | 286 | timeout | 4.245 | — | rank certified; native timeout |

All 16 torsion trials returned the independently determined Sage dimension
and passed exact rational rank checks. In the six completed native comparisons,
the exact reduced matrices were identical byte for byte. The remaining cases
cannot be compared directly to native Sage because the reference timed out.
The native public method may internally compute at greater precision (by design).
Warm-cache performance, alternative PARI and low-weight generator methods,
and asymptotic complexity are outside this comparison.

The source-build benchmark is still running at the time these release-overlay
results were recorded. The original implementation-branch CI built Sage
11.0.rc1 successfully but failed before executing doctests because the
installed sage CLI rejects -t --long; see
https://github.com/sehlen/sage/actions/runs/50610086774.
