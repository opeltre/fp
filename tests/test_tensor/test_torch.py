import pytest

from _test_tensor import _TestTensor
from fp.tensors import Torch

pytestmark = pytest.mark.torch


class TestTorch(_TestTensor):

    T = Torch
