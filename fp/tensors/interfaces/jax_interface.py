from fp.base import struct
from .interface import Interface, DtypeTable, INTERFACES, missing_module
from .numpy_interface import NumpyInterface

try:
    import jax

    HAS_JAX = True

    @struct
    class JaxInterface(Interface):
        module = jax.numpy
        # array class and constructor
        Array = jax.numpy.ndarray
        asarray = jax.numpy.asarray
        # dtypes : jax.numpy.<dtype>(x)
        dtypes = DtypeTable()
        dtypes_bind = "module"

    INTERFACES["jax"] = JaxInterface()

except ModuleNotFoundError:
    jax = missing_module("jax")
    HAS_JAX = False

jnp = jax.numpy if HAS_JAX else missing_module("jax")
