import pytest

from _test_tensor import _TestTensor
from fp.tensors import Tensor

pytestmark = pytest.mark.numpy


class TestTensor(_TestTensor):
    T = Tensor
