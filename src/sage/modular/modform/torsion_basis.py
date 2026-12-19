r"""
Modular form bases via finite-field torsion evaluations

Finite-field evaluations select products of Eisenstein series. The
selected products are expanded over the rationals and certified at
Sturm precision. No assumption on the distribution of samples is
needed for correctness.
"""

from functools import lru_cache
from random import Random

from sage.matrix.constructor import matrix
from sage.rings.integer_ring import ZZ
from sage.rings.finite_rings.finite_field_constructor import GF
from sage.rings.rational_field import QQ
from sage.schemes.elliptic_curves.constructor import EllipticCurve

from .basis_selection import certify_basis
from .eis_series import eisenstein_series_qexp
from .torsion_evaluation import eisenstein_values


def _samples(n, K, count, seed):
    """
    Return at most ``count`` reproducible cyclic level structures.

    EXAMPLES::

        sage: from sage.modular.modform.torsion_basis import _samples
        sage: points = _samples(3, GF(101), 4, 19)
        sage: len(points)
        4
        sage: all(P.order() == 3 for P in points)
        True
    """
    rng = Random(seed)
    p = int(K.order())
    points = []
    for _ in range(max(500, 1000*count)):
        a, b = K(rng.randrange(p)), K(rng.randrange(p))
        if 4*a**3 + 27*b**2 == 0:
            continue
        E = EllipticCurve(K, [a, b])
        if n == 1:
            points.append(E(0))
        else:
            order = E.cardinality()
            if order % n:
                continue
            for _ in range(32):
                x = K(rng.randrange(p))
                if not (x**3 + a*x + b).is_square():
                    continue
                P = (order // n)*E(x, (x**3 + a*x + b).sqrt())
                if P != E(0) and all((n // ell)*P != E(0)
                                     for ell in n.prime_divisors()):
                    points.append(P)
                    break
        if len(points) == count:
            break
    return points


def _products(specs, values, weight, K, dimensions):
    """
    Select independent graded products of evaluation vectors.

    EXAMPLES::

        sage: from sage.modular.modform.torsion_basis import _products
        sage: _products([(2, 2)], [[1, 2]], 4, GF(7), {2: 1, 4: 1})
        [(2,)]
    """
    r = len(specs)
    m = len(values[0])
    spaces = {0: [((0,)*r, [K.one()]*m)]}
    for k in range(2, weight + 1, 2):
        kept = []
        seen = set()
        for j, (w, _) in enumerate(specs):
            if w > k:
                continue
            candidates = kept[:]
            for exp, row in spaces[k-w]:
                e = exp[:j] + (exp[j]+1,) + exp[j+1:]
                if e in seen:
                    continue
                seen.add(e)
                candidates.append((e, [x*y for x, y in zip(row, values[j])]))
            if candidates:
                pivots = matrix(K, [v for _, v in candidates]).transpose().pivots()
                kept = [candidates[i] for i in pivots]
            if len(kept) >= dimensions[k]:
                break
        spaces[k] = kept
    return [e for e, _ in spaces[weight]]


def torsion_basis(M, prec=None, *, prime=1009, seed=19, fallback=True):
    r"""
    Return a certified Fourier basis of a full rational Gamma0 space.

    INPUT:

    - ``M`` -- full space of modular forms on Gamma0 over the rationals
    - ``prec`` -- precision (default: Sturm precision)
    - ``prime`` -- auxiliary prime greater than three, prime to the level
    - ``seed`` -- integer seed for reproducible sampling
    - ``fallback`` -- use the ordinary algorithm if selection fails

    OUTPUT: list of rational power series

    EXAMPLES::

        sage: M = ModularForms(6, 12)
        sage: from sage.modular.modform.torsion_basis import torsion_basis
        sage: B = torsion_basis(M, fallback=False)
        sage: p = M.sturm_bound()
        sage: A = matrix(QQ, [[f[j] for j in range(p)] for f in B])
        sage: C = matrix(QQ, [[f[j] for j in range(p)] for f in M.q_expansion_basis(p)])
        sage: A.row_space() == C.row_space()
        True

    TESTS::

        sage: torsion_basis(ModularForms(11, 2), fallback=False)
        Traceback (most recent call last):
        ...
        RuntimeError: torsion products did not span the space
        sage: len(torsion_basis(ModularForms(11, 2)))
        2
        sage: torsion_basis(M, prime=9)
        Traceback (most recent call last):
        ...
        ValueError: invalid auxiliary prime
    """
    from .ambient_g0 import ModularFormsAmbient_g0_Q

    if not isinstance(M, ModularFormsAmbient_g0_Q):
        raise TypeError("a full rational Gamma0 space is required")
    n, k = ZZ(M.level()), ZZ(M.weight())
    prime = ZZ(prime)
    if prime <= 3 or not prime.is_prime() or n % prime == 0:
        raise ValueError("invalid auxiliary prime")
    bound = M.sturm_bound()
    prec = bound if prec is None else ZZ(prec)
    if prec < 0:
        raise ValueError("precision must be nonnegative")
    P = max(bound, prec, 1)
    D = M.dimension()
    if not D:
        return []
    R = M._q_expansion_ring()
    if k == 0:
        return [R.one().add_bigoh(prec)]
    specs = [(2, d) for d in n.divisors() if d > 1]
    specs += [(w, d) for w in (4, 6) for d in n.divisors()]
    K = GF(prime)
    dimensions = {w: M.group().dimension_modular_forms(w)
                  for w in range(2, k + 1, 2)}
    for count in (2*D+4, 4*D+4):
        samples = _samples(n, K, count, seed)
        if not samples:
            continue
        table = [eisenstein_values(point, n) for point in samples]
        values = [[row[s] for row in table] for s in specs]
        exponents = _products(specs, values, k, K, dimensions)
        if len(exponents) != D:
            continue
        gens = []
        for w, d in specs:
            f = eisenstein_series_qexp(w, P, normalization='constant')
            g = R({d*j: f[j] for j in range((P+d-1)//d)}).add_bigoh(P)
            gens.append(d*g - R(f) if w == 2 else g)

        @lru_cache(None)
        def expand(e):
            if not any(e):
                return R.one().add_bigoh(P)
            i = next(i for i, v in enumerate(e) if v)
            prev = e[:i] + (e[i]-1,) + e[i+1:]
            return gens[i]*expand(prev)

        rows = [expand(e) for e in exponents]
        if certify_basis(rows, D, bound):
            return [f.add_bigoh(prec) for f in rows]
    if fallback:
        return list(M.q_expansion_basis(prec))
    raise RuntimeError("torsion products did not span the space")
