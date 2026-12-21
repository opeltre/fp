class TypeClassMethod:
    """
    Declare a type class method signature, inspected by `Kind` at class creation.

    Example:
    --------
    .. code::

        >>> class Category(Kind):
        ...     @TypeClassMethod
        ...     def Hom(T):
        ...         return (T, T), Type
    """

    def __init__(self, signature):
        self.signature = signature
        self.__doc__ = signature.__doc__

    def __str__(self):
        try:
            return _format_signature(self.signature(_SignatureType()))
        except:
            return "<signature>"

    def __repr__(self):
        try:
            return f"{self.signature.__name__} : {self}"
        except:
            return "<TypeClassMethod>"


class _SignatureCategory:
    """Placeholder category, providing `Hom(src, tgt)` arrows."""

    @staticmethod
    def Hom(src, tgt):
        return _SignatureArrow(src, tgt)


class _SignatureArrow:
    """Placeholder arrow, printed as `src -> tgt`."""

    def __init__(self, src, tgt):
        self.src, self.tgt = src, tgt

    def __str__(self):
        return f"{_format(self.src)} -> {self.tgt}"


class _SignatureType:
    """Placeholder for the type class `T` when stringifying a signature."""

    arity = 1
    src = _SignatureCategory()
    tgt = _SignatureCategory()

    def __call__(self, *As):
        return "T " + " ".join(str(A) for A in As) if As else "T"

    def __str__(self):
        return "T"


def _format_signature(sgn) -> str:
    """Format an evaluated signature `(src..., tgt)` as an arrow `src -> tgt`."""
    if isinstance(sgn, (tuple, list)):
        if len(sgn) == 2:
            return f"{_format(sgn[0])} -> {_format(sgn[1])}"
        src = ", ".join(_format(A) for A in sgn[:-1])
        return f"({src}) -> {_format(sgn[-1])}"
    return str(sgn)


def _format(x) -> str:
    """Format a type expression, parenthesizing nested arrows and tuples."""
    if isinstance(x, (tuple, list)):
        return "(" + ", ".join(_format(A) for A in x) + ")"
    s = str(x)
    return f"({s})" if "->" in s else s
