import pytest

from fp.cartesian import Type, Hom, Prod
from fp.meta.method import Method, ClassMethod
from fp.meta import Var, Functor, Monad
from fp.base import Int, List
from fp.utils.exceptions import SignatureError


class Counter(metaclass=Type):

    def __new__(cls, n: int = 0):
        return object.__new__(cls)

    def __init__(self, n: int = 0):
        self.data = n

    @Method.annotate(lambda T: Hom(T, T))
    def inc(self):
        return self.__class__(self.data + 1)

    @Method
    def mult(self: Var("Counter"), n: Int) -> Var("Counter"):
        return self.__class__(self.data * n)

    @ClassMethod
    def init(cls: Var("Type"), n: Int) -> Var("Type"):
        return cls(n)

    @ClassMethod
    def init_empty(cls: Var("Type")) -> Var("Type"):
        return cls()


class TestMethod:

    def test_type_decorator(self):
        assert isinstance(Counter, Type)

    @staticmethod
    def test_annotate_bound():
        counter = Counter()
        assert (counter.inc.src, counter.inc.tgt) == (Prod(), Counter)

    @staticmethod
    def test_annotate_unbound():
        assert (Counter.inc.src, Counter.inc.tgt) == (Counter, Counter)

    @staticmethod
    def test_decorator_bound():
        counter = Counter(1)
        assert (counter.mult.src, counter.mult.tgt) == (Int, Counter)
        assert counter.mult(2).data == 2

    @staticmethod
    def test_decorator_unbound():
        assert len(Counter.mult.src) == 2

    @staticmethod
    def test_method_get_objtype_none_and_nary():
        counter = Counter(2)
        bound = Counter.__dict__["mult"].__get__(counter, None)
        assert (bound.src, bound.tgt) == (Int, Counter)
        assert bound(3).data == 6

        class Acc(metaclass=Type):
            def __init__(self, n: int = 0):
                self.data = n

            @Method.annotate(lambda T: Hom((T, Int, Int), T))
            def add_pair(self, a, b):
                return self.__class__(self.data + a + b)

        acc = Acc(1)
        p1 = acc.add_pair(2)
        assert (p1.src, p1.tgt) == (Int, Acc)
        assert p1(3).data == 6

    @staticmethod
    def test_method_bad_signature_invalid_annotation():
        with pytest.raises(SignatureError):

            class Bad:
                @Method
                def f(self: "not_a_type") -> Int:
                    return Int(0)

    @staticmethod
    @pytest.mark.xfail(
        raises=KeyError,
        reason="_read_method_signature pops 'return' outside try/except, raising KeyError instead of SignatureError",
    )
    def test_method_bad_signature_missing_return():
        with pytest.raises(SignatureError):

            class Bad:
                @Method
                def f(self: Var("T")):
                    return self

    @staticmethod
    @pytest.mark.xfail(
        raises=IndexError,
        reason="_read_method_signature indexes src_tuple[0] outside try/except, raising IndexError instead of SignatureError",
    )
    def test_method_bad_signature_unannotated_param():
        with pytest.raises(SignatureError):

            class Bad:
                @Method
                def f(self) -> Int:
                    return Int(0)

    @staticmethod
    def test_unannotated_classmethod_plain_class():
        class Plain:
            @ClassMethod
            def foo(cls, x):
                return x

        assert isinstance(Plain.foo, ClassMethod)

    @staticmethod
    def test_classmethod_inheritance_eval():
        fmap_obj = List.fmap
        assert isinstance(fmap_obj, Hom.Object)
        assert List.fmap(Int.add(1))(List(Int)([1, 2, 3])) == List(Int)([2, 3, 4])

        bind_obj = List.bind
        assert isinstance(bind_obj, Hom.Object)
        dup = Hom(Int, List(Int))(lambda x: List(Int)([x, x * 10]))
        assert List.bind(List(Int)([1, 2]), dup) == List(Int)([1, 10, 2, 20])

        class SubList(List, metaclass=Monad):
            @ClassMethod
            def unit(cls, a):
                return cls(type(a))([a, a])

        assert SubList.unit(Int(5)) == SubList(Int)([5, 5])
        assert SubList.fmap(Int.add(1))(SubList(Int)([1, 2])) == SubList(Int)([2, 3])
        assert SubList.bind(SubList(Int)([1]), dup) == SubList(Int)([1, 10])


@pytest.mark.skip("not a type constructor")
class TestClassMethod:

    class Counter2(Counter):

        def __init__(self, n: int = 0):
            self.data = n * 2

    def test_decorator_signature(self):
        assert Counter.init.src == Int
        assert Counter.init.tgt == Counter

    def test_decorator_eval(self):
        ctr = Counter.init(3)
        assert isinstance(ctr, Counter)

    def test_decorator_child_class(self):
        ctr = self.Counter2.init(4)
        assert ctr.data == 8

    def test_decorator_unary(self):
        ctr = Counter.init_empty()
        assert ctr.data == 0
