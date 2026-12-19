r"""
Torsion evaluations of Eisenstein series

These routines evaluate Eisenstein series on elliptic curves with cyclic
level structure. They are intended for selecting candidate products in
a modular forms basis, not for certifying the resulting basis.
"""

from sage.rings.integer_ring import ZZ


def torsion_coordinates(P, n):
    r"""
    Return the abscissas of the nonzero multiples of a torsion point.

    INPUT:

    - ``P`` -- point on an elliptic curve over a prime field of
      characteristic greater than three, in short Weierstrass form
    - ``n`` -- positive integer; exact order of ``P``

    OUTPUT: list of elements of the base field

    EXAMPLES::

        sage: E = EllipticCurve(GF(101), [2, 3])
        sage: P = E(3, 6)
        sage: n = P.order()
        sage: torsion_coordinates(P, n) == [(j*P)[0] for j in range(1, n)]
        True

    TESTS::

        sage: torsion_coordinates(E(0), 1)
        []
        sage: torsion_coordinates(P, 1)
        Traceback (most recent call last):
        ...
        ValueError: the point must have exact order n
        sage: E = EllipticCurve(GF(101), [-1, 0])
        sage: torsion_coordinates(E(0, 0), 2)
        [0]
    """
    n = ZZ(n)
    E = P.curve()
    K = E.base_ring()
    if not K.is_finite() or not K.is_prime_field() or K.characteristic() <= 3:
        raise ValueError("a prime field of characteristic greater than three is required")
    if any(E.a_invariants()[:3]):
        raise ValueError("a short Weierstrass model is required")
    if n < 1 or n * P != E(0) or any((n // ell) * P == E(0) for ell in n.prime_divisors()):
        raise ValueError("the point must have exact order n")
    if n == 1:
        return []
    if n == 2:
        return [P[0]]

    a, b = E.a4(), E.a6()
    x, y = P[0], P[1]
    w = [K.zero(), K.one(), 2*y,
         3*x**4 + 6*a*x**2 + 12*b*x - a**2,
         4*y*(x**6 + 5*a*x**4 + 20*b*x**3 - 5*a**2*x**2
              - 4*a*b*x - 8*b**2 - a**3)]
    inverse = 1 / w[2]
    for j in range(5, n + 1):
        m = j // 2
        if j % 2:
            value = w[m+2]*w[m]**3 - w[m-1]*w[m+1]**3
        else:
            value = inverse*w[m]*(w[m+2]*w[m-1]**2 - w[m-2]*w[m+1]**2)
        w.append(value)
    return [x - w[j-1]*w[j+1]/w[j]**2 for j in range(1, n)]


def eisenstein_values(P, n):
    r"""
    Evaluate Eisenstein generators at a cyclic level structure.

    INPUT:

    - ``P`` -- point of exact order ``n`` as in
      :func:`torsion_coordinates`
    - ``n`` -- positive integer, prime to the base characteristic

    OUTPUT:

    A dictionary indexed by pairs ``(weight, divisor)``. The weight-two
    entries correspond to `d E_2(d\tau)-E_2(\tau)` for `d>1`.
    The other entries correspond to `E_4(d\tau)` and `E_6(d\tau)`.

    EXAMPLES::

        sage: E = EllipticCurve(GF(101), [-1, 0])
        sage: values = eisenstein_values(E(0, 0), 2)
        sage: values[2, 2]
        0
        sage: values[4, 1]
        48
        sage: values[4, 2]
        89

    TESTS::

        sage: eisenstein_values(E(0), 1)[6, 1]
        0
    """
    n = ZZ(n)
    E = P.curve()
    K = E.base_ring()
    if n < 1 or n % K.characteristic() == 0:
        raise ValueError("the level must be positive and prime to the characteristic")
    coordinates = torsion_coordinates(P, n)
    a, b = E.a4(), E.a6()
    values = {}
    for d in n.divisors():
        X = coordinates[n//d-1::n//d] if d > 1 else []
        ap = a - 5*sum(3*x**2 + a for x in X)
        bp = b - 7*sum(5*x**3 + 3*a*x + 2*b for x in X)
        if d > 1:
            values[2, d] = -12*sum(X)/K(d)
        values[4, d] = -48*ap/K(d)**4
        values[6, d] = 864*bp/K(d)**6
    return values
