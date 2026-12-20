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
            T = lambda s: ("T " + str(s))
            return self.signature(T)
        except: 
            return "<signature>"

    def __repr__(self): 
        try:
            return self.signature.__name__ + str(self)
        except: 
            return "<TypeClassMethod>"
