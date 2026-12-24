import pytest

from _test_tensor import _TestTensor
from fp.tensors import Tensor
from fp.tensors.interfaces import INTERFACES

pytestmark = pytest.mark.numpy


class TestTensor(_TestTensor):
    T = Tensor

    @pytest.mark.parametrize("backend", ["unknown", "numpy"])
    def test_use_missing_backend(self, backend, monkeypatch):
        monkeypatch.delitem(INTERFACES, backend, raising=False)
        with pytest.raises(ImportError) as error:
            with Tensor.use(backend):
                pass
        message = str(error.value)
        assert backend in message
        assert "available:" in message
        assert "uv sync --extra <name>" in message
        assert f"uv sync --extra {backend}" not in message
