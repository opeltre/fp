import subprocess
import sys
import pytest
from types import SimpleNamespace
from typing import Any

import fp
from fp import Int, Str
from fp.cartesian import Hom, Prod
from fp.meta import Type, Functor, Monad, TypeClassMethod, Var, Constructor, Kind
from fp.meta.constructor import _get_construct_mode, _Construct
from fp.base import List
from fp.utils.exceptions import SubstitutionError


class TestFunctor:

    class T(Type, metaclass=Functor):
        """A writer functor T(A) = (str, A)"""

        src = Type
        tgt = Type

        class Object(tuple[str, Any], Functor.TopType): ...

        @classmethod
        def fmap(cls, f):
            """Write f to string and act on carried value."""

            @Type.Hom(cls(f.src), cls(f.tgt))
            def map_f(sx):
                s, x = sx
                return (s + f" | {f}", f(x))

            return map_f

    def test_type_subclass(self):
        assert issubclass(self.T, Type)

    def test_object_type(self):
        FA = self.T(fp.Int)
        assert isinstance(FA, type) and isinstance(FA, Type)

    def test_object_init(self):
        FA = self.T(int)
        Fx = FA(("x0", 0))
        assert isinstance(Fx, FA)

    def test_fmap_type(self):
        Flen = self.T.fmap(Str.len)
        assert Flen.src == self.T(Str)
        assert Flen.tgt == self.T(Int)

    def test_fmap_call(self):
        Tx = self.T(Str)(("x", "Hello world!"))
        Tlen = self.T.fmap(Str.len)
        Ty = Tlen(Tx)
        assert Ty[1] == len(Tx[1])
        assert isinstance(Ty, Tlen.tgt)

    def test_bound_map(self):
        Tx = self.T(Str)(("x", "yo"))
        Ty = Tx.map(Str.len)
        assert Ty[1] == 2
        assert isinstance(Ty, self.T(Int))

    def test_fmap_partial_op(self):
        # generic Functor.fmap signature with a partially applied binary operator
        Fmul3 = self.T.fmap(fp.Float.mul(3.0))
        assert Fmul3.src == self.T(fp.Float)
        assert Fmul3.tgt == self.T(fp.Float)
        Tx = self.T(fp.Float)(("x", 2.0))
        Ty = Fmul3(Tx)
        assert isinstance(Ty, self.T(fp.Float))
        assert Ty[1] == 6.0


class TestMonad(TestFunctor):

    class T(TestFunctor.T, metaclass=Monad):
        """A writer monad F(A) = (str, A)"""

        class Object(TestFunctor.T.Object, Monad.TopType): ...

        @classmethod
        def unit(cls, x):
            return cls(type(x))(("", x))

        @classmethod
        def bind(cls, mx, mf):
            MB = mf.tgt
            sx, x = mx
            sy, y = mf(x)
            return MB((sx + sy, y))

    def test_unit(self):
        mx = self.T.unit(Int(3))
        assert isinstance(mx, self.T(Int))

    def test_join(self):
        unit, x = self.T.unit, Int(4)
        mmx = unit(unit(x))
        mx = self.T.join(mmx)
        assert isinstance(mx, self.T(Int))
        assert mx == unit(x)

    def test_bind_bound(self):

        @Type.Hom(Int, self.T(Str))
        def bar(n):
            return ("bar", Str("|" * n))

        Tx = self.T(Int)(("foo", 6))
        Ty = Tx.bind(bar)
        sy, y = Ty
        assert sy == "foobar" and y == "||||||"
        assert isinstance(Ty, self.T(Str))


class TestKind:

    def test_kind_list_methods_signatures(self):
        functor_methods = dict(Functor.list_methods())
        assert "fmap" in functor_methods
        assert isinstance(functor_methods["fmap"], TypeClassMethod)
        functor_sigs = Functor.method_signatures()
        assert "fmap" in functor_sigs
        assert functor_sigs["fmap"] is functor_methods["fmap"].signature

        monad_methods = dict(Monad.list_methods())
        assert {"fmap", "unit", "join", "bind"}.issubset(monad_methods.keys())
        monad_sigs = Monad.method_signatures()
        assert {"fmap", "unit", "join", "bind"}.issubset(monad_sigs.keys())

    def test_holes_tracking(self):
        class MissingFunctor(Type, metaclass=Functor):
            src = Type
            tgt = Type

        assert "fmap" in MissingFunctor._holes_
        assert TestFunctor.T._holes_ == {}
        assert "join" not in TestMonad.T._holes_

    def test_kind_import_no_cycle(self):
        res = subprocess.run(
            [sys.executable, "-c", "import fp.meta.kind"],
            capture_output=True,
            text=True,
        )
        assert res.returncode == 0, res.stderr


class TestKindFormatting:

    def test_functor_kind_fixed_arity(self):
        assert Kind._functor_kind_(1, (), ()) == "* -> *"
        assert Kind._functor_kind_(1, (), ...) == "*ꜝ -> *"
        assert Kind._functor_kind_(2, (1,), (0,)) == "(*ꜝ, *) -> *"
        assert Kind._functor_kind_(3, (), (0, 2)) == "(*ꜝ, *, *ꜝ) -> *"

    def test_functor_kind_varargs(self):
        assert Kind._functor_kind_(..., ..., ...) == "(*, ...) -> *"
        assert Kind._functor_kind_(..., (0, 1), ...) == "(*ꜝ, ...ꜝ) -> *"
        assert Kind._functor_kind_(..., (0,), (1,)) == "(*, ...ꜝ) -> *"

    def test_kind_property_on_instances(self):
        assert List.kind == "* -> *"
        assert Hom.kind == "(*ꜝ, *) -> *"
        assert Prod.kind == "(*, ...) -> *"

    def test_doc_appends_methods_section(self):

        class T(Type, metaclass=Functor):
            """A local test functor."""

            src = Type
            tgt = Type

            @classmethod
            def fmap(cls, f):
                ...

        T._doc_()
        assert "Type Class Methods" in T.__doc__
        assert "* fmap : `(A -> B) -> (T A -> T B)`" in T.__doc__
        assert "* new : `... -> Type`" in T.__doc__

    def test_doc_is_idempotent(self):
        # List is documented at import time by utils.document
        assert List.__doc__.count("Type Class Methods") == 1
        List._doc_()
        List._doc_()
        assert List.__doc__.count("Type Class Methods") == 1


class TestConstructorInternals:

    def test_eval_signature_pair_becomes_hom(self):
        method = SimpleNamespace(signature=lambda T: (Var("A"), Var("B")))
        sgn = List._eval_signature_(method)
        assert (sgn.src, sgn.tgt) == (Var("A"), Var("B"))

    def test_eval_signature_nary_becomes_hom(self):
        method = SimpleNamespace(signature=lambda T: (Var("A"), Var("B"), Var("C")))
        sgn = List._eval_signature_(method)
        assert sgn.src == Type.Prod(Var("A"), Var("B"))
        assert sgn.tgt == Var("C")

    def test_eval_signature_passthrough_non_tuple(self):
        method = SimpleNamespace(signature=lambda T: Var("A"))
        assert List._eval_signature_(method) is Var("A")

    def test_eval_signature_fallback_returns_raw_signature(self):
        def bad(T):
            raise ValueError("nope")

        method = SimpleNamespace(signature=bad)
        assert List._eval_signature_(method) is bad

    def test_eval_signature_type_class_method(self):
        sgn = List._eval_signature_(Monad.bind)
        assert str(sgn) == "List A -> (A -> List B) -> List B"

    def test_get_construct_mode(self):
        assert _get_construct_mode(Int) is _Construct.NEW
        assert _get_construct_mode("A") is _Construct.VARIABLE
        assert _get_construct_mode(Var("A")) is _Construct.VARIABLE
        assert _get_construct_mode(...) is _Construct.VARIABLE
        assert _get_construct_mode("Sub", (List,), {}) is _Construct.SUBCLASS
        assert _get_construct_mode("S", (), (), "doc", {}) is _Construct.STRUCT
        assert _get_construct_mode(Int, dct={}) is _Construct.STRUCT

    def test_cache_new_caches_new_and_variable_modes(self):
        calls = []

        def new(cls, *xs, **ys):
            calls.append(xs)
            return object()

        cached = Constructor._cache_new_(new)
        assert cached(List, Int) is cached(List, Int)
        assert cached(List, "A") is cached(List, "A")
        assert len(calls) == 2

    def test_cache_new_skips_cache_on_subclass_mode(self):
        calls = []

        def new(cls, *xs, **ys):
            calls.append(xs)
            return object()

        cached = Constructor._cache_new_(new)
        first = cached(List, "Sub", (List,), {})
        second = cached(List, "Sub", (List,), {})
        assert first is not second
        assert len(calls) == 2


class TestVarMatching:

    def test_match_leaf(self):
        assert Var("A").match(Int) == {"A": Int}

    def test_match_expression(self):
        assert List(Var("A")).match(List(Int)) == {"A": Int, "...": ()}

    def test_match_prod(self):
        match = Type.Prod(Var("A"), Var("B")).match(Type.Prod(Int, Str))
        assert match == {"A": Int, "B": Str, "...": ()}

    def test_match_conflicting_occurrences_returns_none(self):
        assert Type.Prod(Var("A"), Var("A")).match(Type.Prod(Int, Str)) is None

    def test_match_concrete_mismatch_returns_none(self):
        assert Type.Prod(Var("A"), Int).match(Type.Prod(Str, Str)) is None

    def test_match_without_head_returns_none(self):
        assert List(Var("A")).match(int) is None

    def test_match_arity_mismatch_returns_none(self):
        assert Type.Prod(Var("A")).match(Type.Prod(Int, Str)) is None

    def test_match_ellipsis(self):
        P = Type.Prod
        assert P(Var("A"), Var("...")).match(P(Int, Str, Int)) == {
            "A": Int,
            "...": (Str, Int),
        }
        assert P(Var("..."), Var("A")).match(P(Int, Str, Int)) == {
            "A": Int,
            "...": (Int, Str),
        }

    def test_substitute_leaf(self):
        assert Var("A").substitute({"A": Int}) is Int

    def test_substitute_expression(self):
        assert List(Var("A")).substitute({"A": Int, "...": ()}) is List(Int)

    def test_substitute_ellipsis_tuple(self):
        assert Var("...").substitute({"...": (Int, Str)}) == (Int, Str)

    def test_substitute_accessors(self):
        assert Var("A").src.substitute({"A": List(Int)}) is Type

    def test_substitute_non_type_value_raises(self):
        with pytest.raises(ValueError):
            Var("A").substitute({"A": int})

    def test_substitute_ellipsis_in_expression(self):
        P = Type.Prod
        assert P(Var("...")).substitute({"...": (Int, Str)}) == P(Int, Str)
        assert P(Var("...")).substitute({"...": ()}) == P()
        assert P(Var("A"), Var("...")).substitute({"A": Int, "...": (Str, Int)}) == P(
            Int, Str, Int
        )

    def test_substitute_tuple_for_non_ellipsis_raises(self):
        with pytest.raises(SubstitutionError):
            List(Var("A")).substitute({"A": (Int, Int)})

    def test_substitute_invalid_arity_raises(self):
        with pytest.raises(SubstitutionError):
            List(Var("...")).substitute({"...": (Int, Str)})
