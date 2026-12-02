"""Read a secret from Windows Credential Manager (no plaintext on disk).

Keeps the Coingecko key out of the repo and out of .env files, which the
hackathon rules require ("keep it in an environment variable, out of public
repos"). On non-Windows machines this quietly returns None and the caller falls
back to the COINGECKO_API_KEY environment variable.
"""
import ctypes
import ctypes.wintypes as wt

CRED_TYPE_GENERIC = 1


class CREDENTIAL(ctypes.Structure):
    _fields_ = [
        ("Flags", wt.DWORD),
        ("Type", wt.DWORD),
        ("TargetName", wt.LPWSTR),
        ("Comment", wt.LPWSTR),
        ("LastWritten", wt.FILETIME),
        ("CredentialBlobSize", wt.DWORD),
        ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
        ("Persist", wt.DWORD),
        ("AttributeCount", wt.DWORD),
        ("Attributes", ctypes.c_void_p),
        ("TargetAlias", wt.LPWSTR),
        ("UserName", wt.LPWSTR),
    ]


def get(target):
    """Return the password stored under `target`, or None."""
    if not hasattr(ctypes, "windll"):
        return None
    try:
        advapi = ctypes.windll.advapi32
        ptr = ctypes.POINTER(CREDENTIAL)()
        ok = advapi.CredReadW(ctypes.c_wchar_p(target), CRED_TYPE_GENERIC, 0, ctypes.byref(ptr))
        if not ok:
            return None
        try:
            size = ptr.contents.CredentialBlobSize
            raw = ctypes.string_at(ptr.contents.CredentialBlob, size)
            return raw.decode("utf-16-le", errors="ignore").rstrip("\x00")
        finally:
            advapi.CredFree(ptr)
    except Exception:
        return None
