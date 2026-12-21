import subprocess
import sys
import pytest
from typing import Any

import fp
from fp import Int, Str
from fp.meta import Type, Functor, Monad, TypeClassMethod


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
