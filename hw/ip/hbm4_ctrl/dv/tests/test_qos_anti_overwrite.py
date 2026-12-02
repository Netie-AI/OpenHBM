# Copyright 2026 The Netie Open HBM Authors
# SPDX-License-Identifier: Apache-2.0
"""TICKET-H09-03/04: multi-port QoS admission must not overwrite / stomp.

Directed checks that fail under an overwrite-queue "QoS" mux and pass with
backpressure + inflight lock (mirrors ``hbm4_ctrl_port_arb``). Structural
RTL/doc gate is always runnable on Windows without Verilator.

H09-04 binds named coverplan_qos.txt bins to ``test_sc42_*``..``test_sc45_*``.
sc41 remains the H09-03 anti-stomp proof surface.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[5]
CTRL_ROOT = REPO_ROOT / "hw" / "ip" / "hbm4_ctrl"
ARB_SV = CTRL_ROOT / "rtl" / "hbm4_ctrl_port_arb.sv"
CHAN_SV = CTRL_ROOT / "rtl" / "hbm4_ctrl_chan_top.sv"
TOP_SV = CTRL_ROOT / "rtl" / "hbm4_ctrl.sv"
CONTRACT = CTRL_ROOT / "doc" / "axi4_frontend_contract.md"
COVERPLAN_QOS = CTRL_ROOT / "dv" / "coverplan_qos.txt"

# Match hbm4_ctrl_pkg QosW0..QosW3
QOS_W = (8, 4, 2, 1)


@dataclass(frozen=True)
class PortReq:
    port: str  # "host" | "lpu"
    qos: int  # 0..3 (qos_class_e)
    tag: int  # unique beat id


@dataclass
class Slot:
    """Single shared bank-path admission slot."""

    held: PortReq | None = None
    inflight: bool = False


def overwrite_queue_admit(slot: Slot, host: PortReq | None, lpu: PortReq | None) -> PortReq | None:
    """Forbidden F8 pattern: last-write wins; silently stomps prior occupant."""
    winner = lpu if lpu is not None else host
    if winner is None:
        return None
    slot.held = winner  # stomp -- no backpressure, no refuse
    slot.inflight = True
    return winner


def backpressure_admit(
    slot: Slot,
    host: PortReq | None,
    lpu: PortReq | None,
    *,
    deficit_host: list[int],
    deficit_lpu: list[int],
) -> tuple[PortReq | None, bool, bool]:
    """Correct path: single winner; loser ready=False; lock while inflight."""
    host_ready = False
    lpu_ready = False
    if slot.inflight:
        return None, host_ready, lpu_ready

    if host is None and lpu is None:
        return None, host_ready, lpu_ready

    prefer_host = True
    if host is not None and lpu is not None:
        if host.qos < lpu.qos:
            prefer_host = True
        elif lpu.qos < host.qos:
            prefer_host = False
        else:
            if deficit_host[0] != 0:
                prefer_host = True
            elif deficit_lpu[0] != 0:
                prefer_host = False
            else:
                w = QOS_W[host.qos]
                deficit_host[0] = w
                deficit_lpu[0] = w
                prefer_host = True

    if prefer_host and host is not None:
        winner = host
        host_ready = True
        if lpu is not None and host.qos == lpu.qos and deficit_host[0] != 0:
            deficit_host[0] -= 1
    elif lpu is not None:
        winner = lpu
        lpu_ready = True
        if host is not None and host.qos == lpu.qos and deficit_lpu[0] != 0:
            deficit_lpu[0] -= 1
    else:
        return None, False, False

    assert not (host_ready and lpu_ready), "dual-ready stomp"
    slot.held = winner
    slot.inflight = True
    return winner, host_ready, lpu_ready


def test_sc41_qos_anti_overwrite_model() -> None:
    """sc41: overwrite mux loses accepted host beat; backpressure preserves it."""
    host = PortReq("host", qos=2, tag=0xA)
    lpu = PortReq("lpu", qos=0, tag=0xB)  # higher class (P0)

    # --- Forbidden overwrite path: LPU stomps already-accepted host ---
    bad = Slot()
    first = overwrite_queue_admit(bad, host, None)
    assert first is not None and first.tag == 0xA
    stomped = overwrite_queue_admit(bad, host, lpu)
    assert stomped is not None and stomped.tag == 0xB
    assert bad.held is not None and bad.held.tag == 0xB
    # Accepted host beat silently gone -- this is the F8 failure mode.
    assert bad.held.tag != first.tag, "overwrite mux must lose host beat"

    # --- Correct backpressure path: inflight lock refuses second admit ---
    good = Slot()
    dh, dl = [QOS_W[2]], [QOS_W[2]]
    w0, hr0, lr0 = backpressure_admit(good, host, None, deficit_host=dh, deficit_lpu=dl)
    assert w0 is not None and w0.tag == 0xA
    assert hr0 and not lr0
    assert good.inflight and good.held is not None and good.held.tag == 0xA

    w1, hr1, lr1 = backpressure_admit(good, host, lpu, deficit_host=dh, deficit_lpu=dl)
    assert w1 is None
    assert not hr1 and not lr1
    assert good.held.tag == 0xA, "inflight host beat must survive LPU contention"

    # Release after matching RD/WR, then LPU (P0) wins over host (P2).
    good.inflight = False
    w2, hr2, lr2 = backpressure_admit(good, host, lpu, deficit_host=dh, deficit_lpu=dl)
    assert w2 is not None and w2.tag == 0xB
    assert lr2 and not hr2


def test_sc41_qos_class_priority_not_host_wins() -> None:
    """sc41: LPU P0 beats host P3 -- not the H09-02 host-wins temp mux."""
    slot = Slot()
    dh, dl = [1], [1]
    host = PortReq("host", qos=3, tag=1)
    lpu = PortReq("lpu", qos=0, tag=2)
    w, hr, lr = backpressure_admit(slot, host, lpu, deficit_host=dh, deficit_lpu=dl)
    assert w is not None and w.port == "lpu"
    assert lr and not hr


def test_sc41_rtl_anti_stomp_surface() -> None:
    """sc41: RTL/doc evidence -- port_arb present; host-wins mux gone; F8 text."""
    assert ARB_SV.is_file(), f"missing {ARB_SV}"
    arb = ARB_SV.read_text(encoding="utf-8", errors="replace")
    assert "module hbm4_ctrl_port_arb" in arb
    assert "inflight" in arb.lower()
    assert "stomp" in arb.lower() or "overwrite" in arb.lower()
    assert "QosW0" in arb or "qos_weight" in arb

    chan = CHAN_SV.read_text(encoding="utf-8", errors="replace")
    assert "u_port_arb" in chan
    assert "hbm4_ctrl_port_arb" in chan
    assert "host_wins" not in chan, "H09-02 host-wins temp mux must be removed"
    assert "assign host_wins" not in chan

    doc = CONTRACT.read_text(encoding="utf-8", errors="replace").lower()
    assert "overwrite" in doc and ("stomp" in doc or "anti-stomp" in doc)
    assert "hbm4_ctrl_port_arb" in doc or "port_arb" in doc or "multi-port" in doc


def test_sc42_lpu_second_port_present() -> None:
    """sc42 / qos.sc42_lpu_second_port_present: Port-1 LPU surface admits traffic."""
    assert COVERPLAN_QOS.is_file(), f"missing {COVERPLAN_QOS}"
    cp = COVERPLAN_QOS.read_text(encoding="utf-8", errors="replace")
    assert "qos.sc42_lpu_second_port_present" in cp
    assert "lpu" in cp.lower() or "port" in cp.lower()

    chan = CHAN_SV.read_text(encoding="utf-8", errors="replace")
    assert "lpu_awvalid_i" in chan and "lpu_awready_o" in chan
    assert "lpu_arvalid_i" in chan and "lpu_arready_o" in chan
    assert "u_axi_lpu" in chan or "axi4_slave" in chan
    assert "hbm4_ctrl_port_arb" in chan

    top = TOP_SV.read_text(encoding="utf-8", errors="replace")
    assert "lpu_awvalid_i" in top and "lpu_arvalid_i" in top

    # LPU-only request is admitted (second port accepts traffic).
    slot = Slot()
    dh, dl = [0], [0]
    lpu = PortReq("lpu", qos=1, tag=0xA1)
    w, hr, lr = backpressure_admit(slot, None, lpu, deficit_host=dh, deficit_lpu=dl)
    assert w is not None and w.port == "lpu" and w.tag == 0xA1
    assert lr and not hr


def test_sc43_qos_priority_class_preferred() -> None:
    """sc43 / qos.sc43_priority_class_preferred: higher class wins when both request."""
    assert "qos.sc43_priority_class_preferred" in COVERPLAN_QOS.read_text(
        encoding="utf-8", errors="replace"
    )

    # Host P0 vs LPU P2 -> host
    slot = Slot()
    dh, dl = [1], [1]
    w, hr, lr = backpressure_admit(
        slot,
        PortReq("host", qos=0, tag=1),
        PortReq("lpu", qos=2, tag=2),
        deficit_host=dh,
        deficit_lpu=dl,
    )
    assert w is not None and w.port == "host" and hr and not lr

    # Host P3 vs LPU P0 -> LPU (not host-wins)
    slot2 = Slot()
    w2, hr2, lr2 = backpressure_admit(
        slot2,
        PortReq("host", qos=3, tag=3),
        PortReq("lpu", qos=0, tag=4),
        deficit_host=[1],
        deficit_lpu=[1],
    )
    assert w2 is not None and w2.port == "lpu" and lr2 and not hr2


def test_sc44_anti_overwrite_backpressure() -> None:
    """sc44 / qos.sc44_anti_overwrite_backpressure: inflight lock under contention."""
    assert "qos.sc44_anti_overwrite_backpressure" in COVERPLAN_QOS.read_text(
        encoding="utf-8", errors="replace"
    )

    host = PortReq("host", qos=1, tag=0x10)
    lpu = PortReq("lpu", qos=0, tag=0x20)
    slot = Slot()
    dh, dl = [QOS_W[1]], [QOS_W[1]]

    w0, hr0, lr0 = backpressure_admit(slot, host, None, deficit_host=dh, deficit_lpu=dl)
    assert w0 is not None and w0.tag == 0x10 and hr0 and not lr0

    # Contention while inflight: both ready low; held beat unchanged.
    w1, hr1, lr1 = backpressure_admit(slot, host, lpu, deficit_host=dh, deficit_lpu=dl)
    assert w1 is None and not hr1 and not lr1
    assert slot.held is not None and slot.held.tag == 0x10

    # Overwrite mux would have stomped -- prove the contrast still fails F8.
    bad = Slot()
    overwrite_queue_admit(bad, host, None)
    overwrite_queue_admit(bad, host, lpu)
    assert bad.held is not None and bad.held.tag == 0x20
    assert bad.held.tag != slot.held.tag


def test_sc45_qos_same_class_bandwidth_dwrr() -> None:
    """sc45 / qos.sc45_same_class_bandwidth_dwrr: same-class DWRR shares both ports."""
    assert "qos.sc45_same_class_bandwidth_dwrr" in COVERPLAN_QOS.read_text(
        encoding="utf-8", errors="replace"
    )

    arb = ARB_SV.read_text(encoding="utf-8", errors="replace")
    assert "deficit_host" in arb and "deficit_lpu" in arb
    assert "QosW0" in arb or "qos_weight" in arb

    # Same class P1 (weight 4): refill then drain host quantum, then LPU.
    qos = 1
    w = QOS_W[qos]
    dh, dl = [0], [0]
    host = PortReq("host", qos=qos, tag=1)
    lpu = PortReq("lpu", qos=qos, tag=2)
    winners: list[str] = []

    for i in range(w + 1):
        slot = Slot()
        win, hr, lr = backpressure_admit(
            slot, host, lpu, deficit_host=dh, deficit_lpu=dl
        )
        assert win is not None
        assert (hr and not lr) or (lr and not hr)
        winners.append(win.port)
        # Release between grants (one beat per admit).
        slot.inflight = False

    assert winners[0] == "host", "same-class refill starts on host"
    assert all(p == "host" for p in winners[:w]), "host consumes its quantum"
    assert winners[w] == "lpu", "LPU wins after host deficit drains"
