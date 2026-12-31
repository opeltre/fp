import pytest

from fp import Float, Hom, Int, List
from fp.utils.exceptions import CastError, SubstitutionError
from fp.utils.exceptions import TypeError as FPTypeError


class TestFmapPartialOp:
    """Regression tests for issue #28: `List.fmap` on a partially applied binary operator."""

    def test_partial_op_signature(self):
        mul3 = Float.mul(3.0)
        assert (mul3.src, mul3.tgt, mul3.arity) == (Float, Float, 1)

    def test_fmap_signature(self):
        map3x = List.fmap(Float.mul(3.0))
        assert isinstance(map3x, Hom.Object)
        assert map3x.src == List(Float)
        assert map3x.tgt == List(Float)
        assert map3x.arity == 1

    def test_fmap_call(self):
        xs = List(Float)([1.0, 2.0, 3.0])
        ys = List.fmap(Float.mul(3.0))(xs)
        assert isinstance(ys, List(Float))
        assert list(ys) == [3.0, 6.0, 9.0]
        assert all(isinstance(y, Float) for y in ys)

    def test_fmap_call_untyped_input(self):
        ys = List.fmap(Float.mul(3.0))([1.0, 2.0, 3.0])
        assert isinstance(ys, List(Float))
        assert list(ys) == [3.0, 6.0, 9.0]

    def test_bound_map(self):
        # same pattern through the generic bound Functor.TopType.map
        xs = List(Float)([1.0, 2.0, 3.0])
        ys = xs.map(Float.mul(3.0))
        assert isinstance(ys, List(Float))
        assert list(ys) == [3.0, 6.0, 9.0]

    def test_fmap_mismatched_input(self):
        map3x = List.fmap(Float.mul(3.0))
        nested = List(List(Float))([[1.0, 2.0, 3.0]])
        with pytest.raises((FPTypeError, CastError)):
            map3x(nested)
        with pytest.raises((FPTypeError, CastError)):
            map3x([[1.0, 2.0, 3.0]])
        with pytest.raises((FPTypeError, CastError)):
            map3x(3.0)

    def test_fmap_binary_op_raises_substitution_error(self):
        with pytest.raises(SubstitutionError):
            List.fmap(Int.add)
        map_add3 = List.fmap(Int.add(3))
        assert map_add3.src == List(Int)
        assert map_add3.tgt == List(Int)
