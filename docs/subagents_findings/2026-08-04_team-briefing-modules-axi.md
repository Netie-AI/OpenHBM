---
keywords: modules, axi4, handshake, rfc, integration, hbm4_ctrl, refresh_mgr, addr_map, ecc, 90-day
main_idea: Four leaf IPs are solid in isolation; SoC diagram is aspirational until addr_map/ecc/refresh_mgr wire into hbm4_ctrl; AXI is reduced full with depth-4 FIFOs and no real W/R datapath yet.
---

# Finding: OpenHBM team briefing (modules + AXI + next)

## Agents
- Module inventory [Map all RTL modules](a0ed35a7-2be9-422d-8731-95edfe937e34)
- Locked decisions [Locked design decisions](b90c287d-d405-4ea8-b93b-1f4c63aa75c1)
- AXI deep-dive [AXI4 handshake deep dive](89aedb37-00d7-492e-b9cd-2553896219e2)
- Backlog [Gaps and next work](2d39757e-ba79-479b-8b14-6d51ca642849)

## Golden rules
1. Say "4 leaf IPs / 19 RTL modules" not "14 products".
2. Cross-IP integration is zero today — do not demo SoC diagram as wired.
3. AXI teach-first: valid&&ready; our W requires AW queued; data path stubbed.
4. Locked: RFC 0001, RFC 0002, CLAUDE.md, [SEE-SPEC] CSR timing.
5. Next critical path: clean-room timing -> DRAMsim4 DPI -> phy_shim -> wire leaf IPs -> E2E.

## Artifact
Canvas: openhbm-team-briefing.canvas.tsx
