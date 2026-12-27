import ctypes as c
from uuid import UUID


def set_taskbar_icon(hwnd: int, icon, command: str, app_id: str) -> None:
    """Provide Explorer with the relaunch metadata before setting the window ID."""
    shell = c.oledll.shell32
    iid = UUID("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99").bytes_le
    store = c.c_void_p()
    shell.SHGetPropertyStoreForWindow(c.c_void_p(hwnd), iid, c.byref(store))
    table = c.cast(store, c.POINTER(c.POINTER(c.c_void_p))).contents
    release = c.WINFUNCTYPE(c.c_ulong, c.c_void_p)(table[2])
    put = c.WINFUNCTYPE(c.HRESULT, c.c_void_p, c.c_void_p, c.c_void_p)(table[6])
    try:
        fmtid = UUID("9f4c2855-9f79-4b39-a8d0-e1d42de1d5f3").bytes_le
        for pid, value in [(2, command), (3, f"{icon},0"), (4, "Holy War"), (5, app_id)]:
            key = fmtid + pid.to_bytes(4, "little")
            variant = (c.c_uint64 * 3)()
            buffer = c.create_unicode_buffer(value)
            variant[0] = 31  # VT_LPWSTR
            variant[1] = c.addressof(buffer)
            put(store, key, c.byref(variant))
    finally:
        release(store)
