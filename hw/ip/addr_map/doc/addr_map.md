# `hw/ip/addr_map`

The lighthouse mini-IP for Netie Open HBM. Programmable XOR address mapping
between the system address space and the HBM4 channel/pseudo-channel/
bank-group/bank/row/column tuple. See [RFC 0001](../../../docs/rfcs/0001-addr-map-policy.md)
for the design rationale.

Leaf RTL: `rtl/addr_map.sv`. Geometry and packed types: `rtl/addr_map_pkg.sv`.

## Port and parameter table

Single clock domain `clk_i` / `rst_ni`. Widths from `addr_map_pkg`
(`SaW=64`, `pa_t` packed 33b, `op_e`/`mode_e` 2b, `region_t` packed 81b).

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `clk_i` | in | 1 | clk_i | - |
| `rst_ni` | in | 1 | clk_i | - |
| `req_valid_i` | in | 1 | clk_i | - |
| `req_ready_o` | out | 1 | clk_i | comb (`!rsp_valid_q \|\| rsp_ready_i`) |
| `req_sa_i` | in | 64 (`SaW`) | clk_i | - |
| `req_op_i` | in | 2 (`op_e`) | clk_i | - |
| `rsp_valid_o` | out | 1 | clk_i | `1'b0` |
| `rsp_ready_i` | in | 1 | clk_i | - |
| `rsp_pa_o` | out | 33 (`pa_t`) | clk_i | `'0` |
| `rsp_op_o` | out | 2 (`op_e`) | clk_i | `OP_READ` |
| `rsp_region_hit_o` | out | 1 | clk_i | `1'b0` |
| `cfg_we_i` | in | 1 | clk_i | - |
| `cfg_idx_i` | in | 4 | clk_i | - |
| `cfg_wdata_i` | in | 81 (`region_t`) | clk_i | - |
| `cfg_commit_i` | in | 1 | clk_i | - |
| `cfg_default_mode_i` | in | 2 (`mode_e`) | clk_i | - |

Package parameters (not module ports): `NUM_CHANNELS=32`,
`NUM_PSEUDO_CHANNELS=2`, `NUM_BANK_GROUPS=4`, `NUM_BANKS_PER_GROUP=4`,
`NumRegions=16`.

## Cycle narrative

Canonical happy path (one SA -> PA map with ready/valid):

1. Assert `req_valid_i` with `req_sa_i` / `req_op_i` while `req_ready_o` is
   high (response register empty or being popped this cycle).
2. Same cycle: combinational `addr_map_region_table` lookup + `addr_map_xor`
   produce `mapped_pa` and `lookup_hit` from LIVE regions / default mode.
3. Next rising edge: output register loads `rsp_valid_o`, `rsp_pa_o`,
   `rsp_op_o`, `rsp_region_hit_o`; downstream pops with `rsp_ready_i`.
   Peak throughput: one mapping per cycle when the outreg stays flowing.

## Diagram

Block / dataflow: [`docs/diagrams/addr_map.mmd`](../../../docs/diagrams/addr_map.mmd)

## Block sketch

```
                +-------------------+         +------------------+
   sa_i ----+-> | region_table      | -- region_t --> | addr_map_xor   | -- pa_t -> [outreg] -> rsp_pa_o
            |   | (shadow + LIVE)   |         | (combinational)  |
            |   +-------------------+         +------------------+
            |              ^
            |              | cfg_we / cfg_idx / cfg_wdata / cfg_commit
            |   +-------------------+
   APB --+--+-> | addr_map_reg_top  |
         |      | (reggen-generated)|
         |      +-------------------+
         |
        CSRs: DEFAULT_MODE, COMMIT, STATUS, REGION[16], REGION_BASE_LO[16],
              REGION_XOR_POLY[16]
```

## Files

| Path                                | Purpose                                  |
| ----------------------------------- | ---------------------------------------- |
| `rtl/addr_map_pkg.sv`               | Geometry, types, default polynomials     |
| `rtl/addr_map_xor.sv`               | Combinational XOR-hash mapper            |
| `rtl/addr_map_region_table.sv`      | 16-entry shadow + LIVE region table      |
| `rtl/addr_map_reg_top.sv`           | APB CSR top (regtool placeholder)        |
| `rtl/addr_map.sv`                   | Top wrapper with 1-cycle output register |
| `data/addr_map.hjson`               | CSR description for `regtool.py`         |
| `dv/env/addr_map_ref.py`            | Pure-Python golden                       |
| `dv/tests/test_addr_map.py`         | Cocotb directed + CRT tests              |
| `fpv/addr_map_inj.sby`              | SymbiYosys: bijection BMC                |
| `fpv/addr_map_bound.sby`            | SymbiYosys: output-bound BMC             |

## Scenario traceback

Maps every `dv/coverplan.txt` bin to a repo-local scenario ID and cocotb test.
Scenario IDs are for coverplan/docs traceback (not JEDEC).

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `mode.default_passthrough` | sc01 | `test_sc01_default_mode_passthrough` | empty LIVE table, default mode |
| `region.commit_bank_interleaved` | sc02 | `test_sc02_region_commit_bank_interleaved` | cfg commit then region hit |
| `handshake.backpressure` | sc03 | `test_sc03_handshake_backpressure` | rsp holds / req stalls |

## Open issues

- The reggen tool needs to be vendored (see `hw/vendor/opentitan_regtool.lock.hjson`)
  before `addr_map_reg_top.sv` is replaced by the generated decoder.
- The bijection assertion in `fpv/addr_map_inj.sby` currently runs on the
  combinational core only; the wrapper version is a separate task and
  may need an abstraction over the region-table state.
