r"""
Exact certification of candidate modular form bases
"""

from sage.matrix.constructor import matrix
from sage.rings.integer_ring import ZZ
from sage.rings.rational_field import QQ


def certify_basis(expansions, dimension, precision):
    r"""
    Check that candidate Fourier expansions have the required rank.

    This routine assumes that the candidates are known modular forms in
    the same space and that the supplied dimension is correct. The
    precision must be at least one more than the Sturm bound.

    INPUT:

    - ``expansions`` -- iterable of power series over the rationals
    - ``dimension`` -- nonnegative integer; dimension of the space
    - ``precision`` -- positive integer; number of coefficients to check

    OUTPUT: boolean

    EXAMPLES::

        sage: R.<q> = PowerSeriesRing(QQ)
        sage: certify_basis([1 + q + O(q^3), q + O(q^3)], 2, 3)
        True
        sage: certify_basis([q + O(q^3), 2*q + O(q^3)], 2, 3)
        False

    TESTS::

        sage: certify_basis([], 0, 1)
        True
        sage: certify_basis([q + O(q^2)], 1, 3)
        Traceback (most recent call last):
        ...
        ValueError: insufficient Fourier precision
    """
    dimension = ZZ(dimension)
    precision = ZZ(precision)
    if dimension < 0 or precision < 1:
        raise ValueError("invalid dimension or precision")
    expansions = list(expansions)
    if len(expansions) != dimension:
        return False
    if not expansions:
        return True
    if any(f.prec() < precision for f in expansions):
        raise ValueError("insufficient Fourier precision")
    coefficients = matrix(QQ, [[f[j] for j in range(precision)]
                               for f in expansions])
    return coefficients.rank() == dimension
