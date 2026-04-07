"""Memory stability — detect leaks via periodic snapshots."""

from __future__ import annotations

import gc
import sys
from dataclasses import dataclass


@dataclass
class MemorySnapshot:
    objects: int
    rss_kb: int = 0


def snapshot_memory() -> MemorySnapshot:
    """Take a memory snapshot. RSS only available on platforms with resource."""
    gc.collect()
    objects = len(gc.get_objects())
    rss_kb = 0
    try:
        import resource
        rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    except ImportError:
        # Windows fallback via ctypes (best effort)
        try:
            import ctypes
            from ctypes import wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD),
                    ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            counters = PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(counters)
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.psapi.GetProcessMemoryInfo(
                handle, ctypes.byref(counters), counters.cb
            )
            rss_kb = counters.WorkingSetSize // 1024
        except Exception:
            pass

    return MemorySnapshot(objects=objects, rss_kb=rss_kb)


def detect_growth(
    before: MemorySnapshot,
    after: MemorySnapshot,
    threshold: float = 0.10,
) -> bool:
    """Return True if object count grew by more than `threshold` (e.g. 0.10 = 10%)."""
    if before.objects == 0:
        return False
    growth = (after.objects - before.objects) / before.objects
    return growth > threshold
