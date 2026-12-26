"""Environment pins. Imported by ``cvvbench/__init__.py`` before anything else, so it runs before numpy is loaded.

A8 §4: one BLAS/OpenMP/numba thread and OPENBLAS_CORETYPE=Haswell. The OpenBLAS kernel choice changes trajectories at
~1e-14 relative (I-A8-1), so the pin is part of the golden-hash contract. Under the ``spawn`` start method every worker
re-imports this module before numpy, so the pins hold in workers too (FR R7).
"""
from __future__ import annotations

import os
import sys

PINS = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "NUMBA_NUM_THREADS": "1",
    "OPENBLAS_CORETYPE": "Haswell",
}

_NUMPY_WAS_LOADED = "numpy" in sys.modules
for _k, _v in PINS.items():
    os.environ[_k] = _v          # forced, not setdefault: a different value would break the golden hashes


class EnvPinError(RuntimeError):
    pass


def check(strict: bool = True) -> dict:
    """Verify the pins took effect. Returns a record for env.json. Raises EnvPinError if strict and a pin failed."""
    import numpy as np  # noqa: F401  (imported here so threadpoolctl can see its BLAS)
    from threadpoolctl import threadpool_info

    info = threadpool_info()
    problems = []
    if _NUMPY_WAS_LOADED:
        problems.append("numpy was imported before cvvbench._env; OPENBLAS_CORETYPE may not have applied")
    if os.name == "nt" and not sys.flags.utf8_mode:      # native Windows: every text file is read as UTF-8
        problems.append("Python UTF-8 mode is off: set PYTHONUTF8=1 (scripts/workstation.ps1 does)")
    for lib in info:
        if lib.get("num_threads", 1) != 1:
            problems.append(f"{lib.get('internal_api')} has {lib.get('num_threads')} threads")
        if lib.get("internal_api") == "openblas":
            core = str(lib.get("architecture", ""))
            if core.lower() != "haswell":
                problems.append(f"OpenBLAS core type is {core!r}, not Haswell")
    rec = {"pins": dict(PINS), "threadpools": info, "numpy_loaded_first": _NUMPY_WAS_LOADED, "problems": problems}
    if strict and problems:
        raise EnvPinError("; ".join(problems))
    return rec


# ------------------------------------------------------------------ platform helpers (native Windows fallback, 2026-12-26)
# Linux: /proc and resource, as before. Windows: kernel32 through ctypes (no new package). Used by scripts/run_timing.py
# and scripts/launch.py; they change no result (memory, load and pid checks only).
IS_WINDOWS = os.name == "nt"


def _win_memstatus():
    import ctypes

    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    st = MEMORYSTATUSEX(); st.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(st)):
        raise OSError("GlobalMemoryStatusEx failed")
    return st


def _meminfo_kb(key: str) -> float | None:
    try:
        with open("/proc/meminfo") as fh:
            for line in fh:
                if line.startswith(key + ":"):
                    return float(line.split()[1])
    except OSError:
        return None
    return None


def ram_total_mb() -> float:
    """Physical memory (MB): /proc/meminfo MemTotal, or GlobalMemoryStatusEx on Windows."""
    if IS_WINDOWS:
        return _win_memstatus().ullTotalPhys / 2 ** 20
    kb = _meminfo_kb("MemTotal")
    if kb is None:
        raise RuntimeError("no MemTotal in /proc/meminfo")
    return kb / 1024.0


def mem_available_mb() -> float | None:
    """Available memory (MB): MemAvailable, or ullAvailPhys on Windows; None if unknown."""
    if IS_WINDOWS:
        try:
            return _win_memstatus().ullAvailPhys / 2 ** 20
        except OSError:
            return None
    kb = _meminfo_kb("MemAvailable")
    return None if kb is None else kb / 1024.0


def peak_rss_mb() -> float:
    """Peak resident memory of this process (MB): ru_maxrss (KB on Linux), or PeakWorkingSetSize on Windows."""
    if IS_WINDOWS:
        import ctypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong)] + [
                (n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                               "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                               "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        c = PMC(); c.cb = ctypes.sizeof(PMC)
        if not k.K32GetProcessMemoryInfo(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.byref(c), c.cb):
            raise OSError("K32GetProcessMemoryInfo failed")
        return c.PeakWorkingSetSize / 2 ** 20
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def loadavg_1min() -> float | None:
    """1-minute load average; None where the platform has none (Windows: printed as 'not available')."""
    if IS_WINDOWS:
        return None
    try:
        with open("/proc/loadavg") as fh:
            return float(fh.read().split()[0])
    except OSError:
        return None


def pid_alive(pid: int) -> bool:
    """Is process pid running? Never sends a signal on Windows (os.kill(pid, 0) would TERMINATE it there)."""
    if IS_WINDOWS:
        import ctypes
        k = ctypes.windll.kernel32
        k.OpenProcess.restype = ctypes.c_void_p
        h = k.OpenProcess(0x1000, False, int(pid))            # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ctypes.GetLastError() == 5                   # access denied: it exists
        try:
            code = ctypes.c_ulong()
            ok = k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(code))
            return bool(ok) and code.value == 259               # STILL_ACTIVE
        finally:
            k.CloseHandle(ctypes.c_void_p(h))
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def keep_awake() -> bool:
    """Windows: ask the system not to sleep while this process runs (SetThreadExecutionState, ES_CONTINUOUS |
    ES_SYSTEM_REQUIRED). A request of this process only, released when it ends: no power setting is changed; the
    display may still turn off and the screen may lock. Elsewhere a no-op. Returns True if the request was accepted."""
    if not IS_WINDOWS:
        return False
    import ctypes
    k = ctypes.windll.kernel32
    k.SetThreadExecutionState.restype = ctypes.c_uint
    return bool(k.SetThreadExecutionState(ctypes.c_uint(0x80000000 | 0x00000001)))


def env_record() -> dict:
    """Machine/software record written into every run directory as env.json (A8 §4)."""
    import platform
    import importlib.metadata as md

    rec = check(strict=False)
    pk = {}
    for p in ("numpy", "scipy", "pandas", "pandapower", "simbench", "numba", "llvmlite", "threadpoolctl", "pyarrow"):
        try:
            pk[p] = md.version(p)
        except md.PackageNotFoundError:
            pk[p] = None
    cpu = platform.processor()
    try:
        with open("/proc/cpuinfo" if not IS_WINDOWS else os.devnull) as fh:
            for line in fh:
                if line.startswith("model name"):
                    cpu = line.split(":", 1)[1].strip()
                    break
    except OSError:
        pass
    rec.update(python=sys.version, platform=platform.platform(), cpu=cpu, packages=pk)
    return rec
