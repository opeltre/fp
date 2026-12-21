"""Skip tests marked for a numerical backend that is not installed."""

import importlib.util

import pytest

BACKENDS = ("numpy", "jax", "torch")


def pytest_collection_modifyitems(items):
    """Add a skip marker to items whose marked backend module is absent."""
    missing = {b for b in BACKENDS if importlib.util.find_spec(b) is None}
    for item in items:
        for backend in missing:
            if item.get_closest_marker(backend) is not None:
                item.add_marker(
                    pytest.mark.skip(reason=f"{backend} backend not installed")
                )
                break
