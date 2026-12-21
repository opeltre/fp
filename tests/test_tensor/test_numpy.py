import pytest

from _test_tensor import _TestTensor
from fp.tensors import Numpy

pytestmark = pytest.mark.numpy


class TestNumpy(_TestTensor):
    T = Numpy
