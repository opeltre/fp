import pytest
import fp


class TestStruct:

    @fp.struct
    class Person:
        name: fp.Str
        number: fp.List(fp.Int)
        job: fp.Str = "Pizzaiolo"

    @fp.struct
    class Chiller:
        name: fp.Str

    @pytest.fixture(scope="class")
    def joe(self):
        return self.Person("joe", [0, 4, 3, 2])

    @pytest.fixture(scope="class")
    def jack(self):
        return self.Person("jack", [0, 1, 2, 3], "Plumber")

    def test_attributes_default(self, joe):
        assert joe.name == "joe"
        assert joe.number == [0, 4, 3, 2]
        assert joe.job == "Pizzaiolo"

    def test_attributes_no_default(self, jack):
        assert jack.name == "jack"
        assert jack.job == "Plumber"

    def test_field_getter(self):
        assert self.Person.name.src == self.Person
        assert self.Person.name.tgt == fp.Str

    def test_field_setter(self):
        assert self.Person.name.set.src == fp.Prod(fp.Str, self.Person)
        assert self.Person.name.set.tgt == self.Person

    def test_field_putter(self):
        assert self.Person.number.put.src == fp.Prod(fp.List(fp.Int), self.Person)
        assert self.Person.number.put.tgt == self.Person

    def test_get(self, joe):
        assert self.Person.job(joe) == "Pizzaiolo"

    def test_set(self, jack):
        jack2 = self.Person.job.set("Rock star")(jack)
        assert jack.job == "Plumber" and jack2.job == "Rock star"

    def test_put(self, jack):
        self.Person.job.put("Rock star")(jack)
        assert jack.job == "Rock star"

    def test_pull(self, jack):
        retired_jack = jack.pull(self.Chiller)
        assert isinstance(retired_jack, self.Chiller)
        assert retired_jack.name == "jack"

    def test_eq(self):
        p1 = self.Person("joe", [1, 2], "Baker")
        p2 = self.Person("joe", [1, 2], "Baker")
        p3 = self.Person("joe", [1, 2], "Chef")
        assert p1 == p2
        assert not (p1 == p3)
        assert not (p1 == self.Chiller("joe"))
        assert not (p1 == ("joe", [1, 2], "Baker"))

    def test_set_put_wrong_type(self, jack):
        chiller = self.Chiller("c")
        with pytest.raises((fp.utils.CastError, fp.utils.TypeError, TypeError)):
            self.Person.number.set("x")(jack)
        with pytest.raises((fp.utils.CastError, fp.utils.TypeError, TypeError)):
            self.Person.name.set("x")(chiller)
        with pytest.raises((fp.utils.CastError, fp.utils.TypeError, TypeError)):
            self.Person.number.put("x")(jack)
        with pytest.raises((fp.utils.CastError, fp.utils.TypeError, TypeError)):
            self.Person.name.put("x")(chiller)

    def test_put_returns_mutated(self):
        p = self.Person("ann", [1, 2])
        res = self.Person.job.put("Chef")(p)
        assert res is p
        assert p.job == "Chef"

    def test_uncurried_set_put(self, jack):
        p = self.Person("ann", [1, 2])
        jack2 = self.Person.job.set("A", jack)
        assert jack2.job == "A"
        assert jack2 is not jack
        res = self.Person.job.put("B", p)
        assert res is p
        assert p.job == "B"

    def test_field_composition(self, joe):
        str_len = fp.Hom(fp.Str, fp.Int)(len)
        assert (self.Person.name >> str_len)(joe) == 3
        with pytest.raises((fp.utils.CastError, fp.utils.TypeError, TypeError)):
            (self.Person.name >> str_len)(self.Chiller("c"))

    def test_pull_variants(self, joe):
        @fp.struct
        class Worker:
            name: fp.Str
            job: fp.Str

        class Employee(self.Chiller):
            job: fp.Str

        @fp.struct
        class Other:
            age: fp.Int

        w = joe.pull(Worker)
        assert isinstance(w, Worker)
        assert w.name == "joe" and w.job == "Pizzaiolo"

        e = Employee("ann", "Dev")
        c = e.pull(self.Chiller)
        assert isinstance(c, self.Chiller)
        assert c.name == "ann"

        with pytest.raises(AttributeError):
            joe.pull(Other)

    def test_hash_identity(self):
        p1 = self.Person("joe", [1, 2], "Baker")
        p2 = self.Person("joe", [1, 2], "Baker")
        assert len({p1, p2}) == 2

    def test_values_order(self):
        p = self.Person("jack", [0, 1, 2, 3], "Plumber")
        assert list(p.values()) == ["jack", [0, 1, 2, 3], "Plumber"]

    def test_field_names(self):
        assert self.Person.name.__name__ == ".name"
        assert self.Person.name.set.__name__ == ".name.set"
        assert self.Person.name.put.__name__ == ".name.put"

    def test_cofmap_not_implemented(self):
        with pytest.raises(NotImplementedError):
            fp.Struct.cofmap(lambda x: x)
