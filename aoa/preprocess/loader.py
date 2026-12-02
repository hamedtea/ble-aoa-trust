"""Load the raw data set with a restricted unpickler and select the room packets (7,087)."""
import io
import pickle
import numpy as np
import pandas as pd

_ALLOWED_PREFIX = ("numpy", "pandas", "collections", "datetime", "builtins", "_codecs", "copyreg", "decimal", "pytz", "dateutil")
_BLOCKED = {("builtins", n) for n in ("eval", "exec", "compile", "open", "__import__", "getattr", "setattr", "input")}


class _Restricted(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in _BLOCKED or not module.startswith(_ALLOWED_PREFIX):
            raise pickle.UnpicklingError(f"blocked global {module}.{name}")
        return super().find_class(module, name)


def _joblib_unpickler():
    from joblib.numpy_pickle import NumpyUnpickler

    class U(NumpyUnpickler):
        def find_class(self, module, name):
            if module == "joblib.numpy_pickle" and name in ("NumpyArrayWrapper", "NDArrayWrapper", "ZNDArrayWrapper"):
                return super().find_class(module, name)
            if (module, name) in _BLOCKED or not module.startswith(_ALLOWED_PREFIX):
                raise pickle.UnpicklingError(f"blocked global {module}.{name}")
            return super().find_class(module, name)
    return U


def load_raw(path):
    """Never modifies the file. Accepts a plain pickle or the zlib-compressed joblib file (dfs_ipin2027.joblib).
    Run Python with -I when the file is untrusted."""
    with open(path, "rb") as f:
        b = f.read()
    if b[:1] == b"x":                                   # zlib header: joblib file
        import zlib
        return _joblib_unpickler()(str(path), io.BytesIO(zlib.decompress(b)), ensure_native_byte_order=True).load()
    return _Restricted(io.BytesIO(b)).load()


def select_packets(dfs):
    """room_3000 + room_7000; drop packets without y and tag coordinates equal to 3."""
    df = pd.concat([dfs["room_3000"], dfs["room_7000"]], ignore_index=True)
    df["x"] = df["xy"].apply(lambda v: v.get("x"))
    df["y"] = df["xy"].apply(lambda v: v.get("y"))
    return df[df.y.notna() & (df.x != 3) & (df.y != 3)].reset_index(drop=True)
