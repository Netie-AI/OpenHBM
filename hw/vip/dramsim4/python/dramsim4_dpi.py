"""Thin Python wrapper around the DRAMsim4 BFM.

Prefers the shared-library / DPI surface at ``hw/vip/dramsim4/dpi/`` when the
host has built ``libdramsim4_dpi`` (ctypes). If the library is absent or fails
to load, falls back to a clearly labeled in-process stub FSM so unit tests can
still exercise command sequencing -- that stub is **not** the DPI BFM and must
not be claimed as such in README or gates.

Usage from cocotb:

    from hw.vip.dramsim4.python.dramsim4_dpi import DramSim4
    bfm = DramSim4("hw/vip/dramsim4/cfg/hbm4_8gbps.ini")
    print(bfm.backend)              # "dpi" or "stub"
    bfm.tick()
    bfm.cmd_act(ch=0, pch=0, bg=0, ba=0, row=0x1234)
    bfm.cmd_rd(ch=0, pch=0, bg=0, ba=0, col=0)
    data = bfm.poll_read(ch=0, pch=0)
"""

from __future__ import annotations

import configparser
import ctypes
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

_DPI_DIR = Path(__file__).resolve().parents[1] / "dpi"
_LIB_CANDIDATES = (
    _DPI_DIR / "build" / "libdramsim4_dpi.so",
    _DPI_DIR / "build" / "libdramsim4_dpi.dylib",
    _DPI_DIR / "build" / "libdramsim4_dpi.dll",
    _DPI_DIR / "build" / "dramsim4_dpi.dll",
)


def _find_shared_lib() -> Path | None:
    env = os.environ.get("DRAMSIM4_DPI_LIB")
    if env:
        p = Path(env)
        if p.is_file():
            return p
    for cand in _LIB_CANDIDATES:
        if cand.is_file():
            return cand
    return None


def _load_lib(path: Path) -> ctypes.CDLL:
    lib = ctypes.CDLL(str(path))
    lib.dramsim4_init.argtypes = [ctypes.c_char_p]
    lib.dramsim4_init.restype = ctypes.c_int
    lib.dramsim4_shutdown.argtypes = []
    lib.dramsim4_shutdown.restype = None
    lib.dramsim4_tick.argtypes = []
    lib.dramsim4_tick.restype = None
    lib.dramsim4_cmd_act.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.dramsim4_cmd_act.restype = None
    lib.dramsim4_cmd_pre.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.dramsim4_cmd_pre.restype = None
    lib.dramsim4_cmd_rd.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.dramsim4_cmd_rd.restype = None
    lib.dramsim4_cmd_wr.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
    ]
    lib.dramsim4_cmd_wr.restype = None
    lib.dramsim4_poll_read.argtypes = [
        ctypes.c_int,
        ctypes.c_int,
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
        ctypes.POINTER(ctypes.c_int),
    ]
    lib.dramsim4_poll_read.restype = ctypes.c_int
    lib.dramsim4_using_dramsim3.argtypes = []
    lib.dramsim4_using_dramsim3.restype = ctypes.c_int
    lib.dramsim4_cycle.argtypes = []
    lib.dramsim4_cycle.restype = ctypes.c_uint64
    return lib


@dataclass
class BankState:
    open_row: int | None = None
    last_act_cycle: int = -1
    last_rd_cycle: int = -1
    last_wr_cycle: int = -1


@dataclass
class DramSim4:
    config_path: Path | str
    cycle: int = 0
    banks: dict[tuple[int, int, int, int], BankState] = field(default_factory=dict)
    pending_reads: list[tuple[int, tuple[int, int, int, int, int], int]] = field(
        default_factory=list
    )
    cl: int = 24
    backend: str = "stub"  # "dpi" when shared lib loaded; never claim stub == dpi
    _lib: object | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        cfg = configparser.ConfigParser()
        cfg.read(self.config_path)
        try:
            # VIP ini may carry "; comment" on the same line as the value.
            cl_tok = cfg["timing"]["CL"].split(";", 1)[0].strip()
            self.cl = int(cl_tok)
        except (KeyError, ValueError):
            self.cl = 24

        lib_path = _find_shared_lib()
        if lib_path is None:
            self.backend = "stub"
            self._lib = None
            return
        try:
            lib = _load_lib(lib_path)
            rc = lib.dramsim4_init(str(Path(self.config_path).resolve()).encode("utf-8"))
            if rc != 0:
                self.backend = "stub"
                self._lib = None
                print(
                    f"[dramsim4_dpi] shared lib present but init failed rc={rc}; "
                    "using stub fallback (not DPI)",
                    file=sys.stderr,
                )
                return
            self._lib = lib
            self.backend = "dpi"
        except OSError as exc:
            self.backend = "stub"
            self._lib = None
            print(
                f"[dramsim4_dpi] failed to load {lib_path}: {exc}; "
                "using stub fallback (not DPI)",
                file=sys.stderr,
            )

    # ---- public API ----
    def tick(self) -> None:
        if self._lib is not None:
            self._lib.dramsim4_tick()
            self.cycle = int(self._lib.dramsim4_cycle())
            return
        self.cycle += 1

    def cmd_act(self, ch: int, pch: int, bg: int, ba: int, row: int) -> None:
        if self._lib is not None:
            self._lib.dramsim4_cmd_act(ch, pch, bg, ba, row)
            return
        b = self.banks.setdefault((ch, pch, bg, ba), BankState())
        b.open_row = row
        b.last_act_cycle = self.cycle

    def cmd_pre(self, ch: int, pch: int, bg: int, ba: int) -> None:
        if self._lib is not None:
            self._lib.dramsim4_cmd_pre(ch, pch, bg, ba)
            return
        b = self.banks.setdefault((ch, pch, bg, ba), BankState())
        b.open_row = None

    def cmd_rd(self, ch: int, pch: int, bg: int, ba: int, col: int) -> None:
        if self._lib is not None:
            self._lib.dramsim4_cmd_rd(ch, pch, bg, ba, col)
            return
        b = self.banks.setdefault((ch, pch, bg, ba), BankState())
        if b.open_row is None:
            raise RuntimeError(f"RD without open row at ch={ch} pch={pch} bg={bg} ba={ba}")
        deadline = self.cycle + self.cl
        self.pending_reads.append((deadline, (ch, pch, bg, ba, col), b.open_row))
        b.last_rd_cycle = self.cycle

    def cmd_wr(self, ch: int, pch: int, bg: int, ba: int, col: int) -> None:
        if self._lib is not None:
            self._lib.dramsim4_cmd_wr(ch, pch, bg, ba, col)
            return
        b = self.banks.setdefault((ch, pch, bg, ba), BankState())
        if b.open_row is None:
            raise RuntimeError(f"WR without open row at ch={ch} pch={pch} bg={bg} ba={ba}")
        b.last_wr_cycle = self.cycle

    def poll_read(self, ch: int, pch: int) -> tuple[int, int, int, int, int, int] | None:
        """Return (ch, pch, bg, ba, col, row) once ready, else None."""
        if self._lib is not None:
            bg = ctypes.c_int()
            ba = ctypes.c_int()
            col = ctypes.c_int()
            row = ctypes.c_int()
            ok = self._lib.dramsim4_poll_read(
                ch, pch, ctypes.byref(bg), ctypes.byref(ba), ctypes.byref(col),
                ctypes.byref(row),
            )
            if ok:
                return (ch, pch, bg.value, ba.value, col.value, row.value)
            return None
        for i, (deadline, key, row) in enumerate(self.pending_reads):
            if key[0] == ch and key[1] == pch and self.cycle >= deadline:
                self.pending_reads.pop(i)
                return (*key, row)
        return None

    def shutdown(self) -> None:
        if self._lib is not None:
            self._lib.dramsim4_shutdown()
            self._lib = None
            self.backend = "stub"
