"""Minimal read-only HDF5/NetCDF-4 reader via ctypes on the system libhdf5 (no h5py/netCDF4 available).

Reads root-level numeric datasets and root attributes. Tested in code/tests/test_h5mini.py.
"""
from __future__ import annotations

import ctypes as C
import numpy as np

_lib = None
hid_t = C.c_int64
herr_t = C.c_int
hsize_t = C.c_ulonglong


def lib():
    global _lib
    if _lib is None:
        L = C.CDLL("libhdf5_serial.so.103")
        L.H5open()
        L.H5Fopen.restype = hid_t
        L.H5Fopen.argtypes = [C.c_char_p, C.c_uint, hid_t]
        L.H5Fclose.argtypes = [hid_t]
        L.H5Dopen2.restype = hid_t
        L.H5Dopen2.argtypes = [hid_t, C.c_char_p, hid_t]
        L.H5Dclose.argtypes = [hid_t]
        L.H5Dget_space.restype = hid_t
        L.H5Dget_space.argtypes = [hid_t]
        L.H5Dget_type.restype = hid_t
        L.H5Dget_type.argtypes = [hid_t]
        L.H5Sget_simple_extent_ndims.argtypes = [hid_t]
        L.H5Sget_simple_extent_dims.argtypes = [hid_t, C.POINTER(hsize_t), C.POINTER(hsize_t)]
        L.H5Sclose.argtypes = [hid_t]
        L.H5Tclose.argtypes = [hid_t]
        L.H5Tget_class.argtypes = [hid_t]
        L.H5Tget_size.restype = C.c_size_t
        L.H5Tget_size.argtypes = [hid_t]
        L.H5Tis_variable_str.argtypes = [hid_t]
        L.H5Dread.argtypes = [hid_t, hid_t, hid_t, hid_t, hid_t, C.c_void_p]
        L.H5Aopen_by_name.restype = hid_t
        L.H5Aopen_by_name.argtypes = [hid_t, C.c_char_p, C.c_char_p, hid_t, hid_t]
        L.H5Aget_type.restype = hid_t
        L.H5Aget_type.argtypes = [hid_t]
        L.H5Aget_space.restype = hid_t
        L.H5Aget_space.argtypes = [hid_t]
        L.H5Aread.argtypes = [hid_t, hid_t, C.c_void_p]
        L.H5Aclose.argtypes = [hid_t]
        L.H5Aget_num_attrs.argtypes = [hid_t]
        L.H5Aopen_idx.restype = hid_t
        L.H5Aopen_idx.argtypes = [hid_t, C.c_uint]
        L.H5Aget_name.restype = C.c_ssize_t
        L.H5Aget_name.argtypes = [hid_t, C.c_size_t, C.c_char_p]
        L.H5Gopen2.restype = hid_t
        L.H5Gopen2.argtypes = [hid_t, C.c_char_p, hid_t]
        L.H5Gclose.argtypes = [hid_t]
        L.H5Eset_auto2.argtypes = [hid_t, C.c_void_p, C.c_void_p]
        L.H5Eset_auto2(0, None, None)  # silence HDF5 error stack printing
        _lib = L
    return _lib


def _native(name):
    return hid_t.in_dll(lib(), name).value


H5T_FLOAT, H5T_INTEGER, H5T_STRING = 1, 0, 3


def _shape(space):
    L = lib()
    n = L.H5Sget_simple_extent_ndims(space)
    dims = (hsize_t * max(n, 1))()
    L.H5Sget_simple_extent_dims(space, dims, None)
    return tuple(int(dims[i]) for i in range(n))


class H5File:
    def __init__(self, path: str):
        self.L = lib()
        self.fid = self.L.H5Fopen(path.encode(), 0, 0)  # H5F_ACC_RDONLY, H5P_DEFAULT
        if self.fid < 0:
            raise OSError(f"cannot open {path}")

    def close(self):
        self.L.H5Fclose(self.fid)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    def read(self, name: str) -> np.ndarray:
        L = self.L
        did = L.H5Dopen2(self.fid, name.encode(), 0)
        if did < 0:
            raise KeyError(name)
        sp, tp = L.H5Dget_space(did), L.H5Dget_type(did)
        shp, cls = _shape(sp), L.H5Tget_class(tp)
        try:
            if cls == H5T_FLOAT:
                out = np.empty(shp, np.float64)
                mem = _native("H5T_NATIVE_DOUBLE_g")
            elif cls == H5T_INTEGER:
                out = np.empty(shp, np.int64)
                mem = _native("H5T_NATIVE_LLONG_g")
            else:
                raise TypeError(f"{name}: unsupported class {cls}")
            if L.H5Dread(did, mem, 0, 0, 0, out.ctypes.data) < 0:
                raise OSError(f"read failed {name}")
            return out
        finally:
            L.H5Sclose(sp)
            L.H5Tclose(tp)
            L.H5Dclose(did)

    def attrs(self, obj: str = "/") -> dict:
        L = self.L
        out = {}
        gid = L.H5Gopen2(self.fid, obj.encode(), 0)
        if gid < 0:
            gid = L.H5Dopen2(self.fid, obj.encode(), 0)
        n = L.H5Aget_num_attrs(gid)
        for k in range(n):
            aid = L.H5Aopen_idx(gid, k)
            buf = C.create_string_buffer(256)
            L.H5Aget_name(aid, 256, buf)
            name = buf.value.decode()
            tp, sp = L.H5Aget_type(aid), L.H5Aget_space(aid)
            cls = L.H5Tget_class(tp)
            size = int(np.prod(_shape(sp))) if _shape(sp) else 1
            try:
                if cls == H5T_STRING:
                    if L.H5Tis_variable_str(tp) > 0:
                        p = (C.c_char_p * size)()
                        L.H5Aread(aid, tp, p)
                        out[name] = p[0].decode() if size == 1 else [x.decode() for x in p]
                    else:
                        sz = L.H5Tget_size(tp)
                        b = C.create_string_buffer(sz * size)
                        L.H5Aread(aid, tp, b)
                        out[name] = b.raw.rstrip(b"\x00").decode(errors="replace")
                elif cls == H5T_FLOAT:
                    v = np.empty(size, np.float64)
                    L.H5Aread(aid, _native("H5T_NATIVE_DOUBLE_g"), v.ctypes.data)
                    out[name] = float(v[0]) if size == 1 else v
                elif cls == H5T_INTEGER:
                    v = np.empty(size, np.int64)
                    L.H5Aread(aid, _native("H5T_NATIVE_LLONG_g"), v.ctypes.data)
                    out[name] = int(v[0]) if size == 1 else v
            finally:
                L.H5Tclose(tp)
                L.H5Sclose(sp)
                L.H5Aclose(aid)
        return out

    def read_str(self, name: str) -> str:
        """Scalar or 1-D string dataset (fixed or variable length)."""
        L = self.L
        did = L.H5Dopen2(self.fid, name.encode(), 0)
        if did < 0:
            raise KeyError(name)
        sp, tp = L.H5Dget_space(did), L.H5Dget_type(did)
        try:
            shp = _shape(sp)
            size = int(np.prod(shp)) if shp else 1
            if L.H5Tget_class(tp) != H5T_STRING:
                raise TypeError(name)
            if L.H5Tis_variable_str(tp) > 0:
                p = (C.c_char_p * size)()
                L.H5Dread(did, tp, 0, 0, 0, p)
                vals = [x.decode() if x else "" for x in p]
            else:
                sz = L.H5Tget_size(tp)
                b = C.create_string_buffer(sz * size)
                L.H5Dread(did, tp, 0, 0, 0, b)
                vals = [b.raw[i * sz:(i + 1) * sz].rstrip(b"\x00").decode(errors="replace") for i in range(size)]
            return vals[0] if size == 1 else "".join(vals)
        finally:
            L.H5Sclose(sp)
            L.H5Tclose(tp)
            L.H5Dclose(did)
