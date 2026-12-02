# `hw/ip/ecc`

Reed-Solomon symbol ECC over GF(2^8) for ChipKill-style protection on the
128-bit HBM4 data path. v0.2 replaces the legacy SEC-DED-only block with
`ecc_encode` / `ecc_decode` and a top-level `ecc` wrapper.

Leaf RTL: `rtl/ecc.sv`. Encode/decode cores are combinational; the top
registers inputs and outputs (2-cycle path end-to-end).

## Port and parameter table

Single clock domain `clk_i` / `rst_ni` (async assert, sync deassert).

| name | dir | width | clock domain | reset value |
| --- | --- | --- | --- | --- |
| `clk_i` | in | 1 | clk_i | - |
| `rst_ni` | in | 1 | clk_i | - |
| `data_i` | in | 128 | clk_i | - |
| `ecc_i` | in | 16 | clk_i | - |
| `data_o` | out | 128 | clk_i | `'0` |
| `ecc_o` | out | 16 | clk_i | `'0` |
| `syndrome_o` | out | 16 | clk_i | `'0` |
| `ce_o` | out | 1 | clk_i | `1'b0` |
| `ue_o` | out | 1 | clk_i | `1'b0` |

Parameters: none on the top wrapper (RS(18,16) geometry lives in `ecc_pkg`).

## Cycle narrative

Canonical happy path (write encode + read decode on the registered top):

1. Drive `data_i` (payload) and `ecc_i` (stored check symbols on decode path);
   on the rising edge, `din_r` / `ecc_r` capture the inputs.
2. Combinational `ecc_encode` / `ecc_decode` run on the captured words and
   produce `enc_ecc`, corrected `dec_data`, `dec_syn`, `dec_ce`, `dec_ue`.
3. On the next rising edge, outputs update: `ecc_o` / `data_o` /
   `syndrome_o` / `ce_o` / `ue_o` hold the encode/decode results.

Cores alone are 0-cycle; use the top when a registered boundary is required.

## Diagram

Encode / decode path: [`docs/diagrams/ecc.mmd`](../../../docs/diagrams/ecc.mmd)

## Block sketch

```
  data_i[127:0] --> [inreg] --> ecc_encode --> [outreg] --> ecc_o[15:0]
                     |
  data_i + ecc_i --> [inreg] --> ecc_decode --> [outreg] --> data_o, ce_o, ue_o
```

## Files

| Path | Purpose |
| --- | --- |
| `rtl/ecc_pkg.sv` | GF(2^8) tables, RS(18,16) codeword helpers |
| `rtl/gf_tables.inc.sv` | Generated GF multiply tables (`dv/gen_gf_sv.py`) |
| `rtl/ecc_encode.sv` | Combinational RS encoder |
| `rtl/ecc_decode.sv` | Combinational RS decoder (corrects 1 symbol) |
| `rtl/ecc.sv` | Top wrapper (registered I/O) |
| `data/ecc.hjson` | IP metadata (no CSRs in v0.2) |
| `dv/env/ecc_ref.py` | Pure-Python golden |
| `dv/tests/test_ecc.py` | Cocotb directed + random tests |
| `fpv/ecc_rs_roundtrip.sby` | SymbiYosys: zero-data syndrome BMC |
| `fpv/ecc_wrapper.sv` | Formal wrapper (sv2v-flattened) |
| `dv/mcy/` | Mutation coverage (MCY) |

## Scenario traceback

Maps every `dv/coverplan.txt` bin to a repo-local scenario ID and cocotb test.
Scenario IDs are for coverplan/docs traceback (not JEDEC).

| bin | scenario | test | notes |
| --- | --- | --- | --- |
| `ecc_mode.clean_roundtrip` | sc01 | `test_sc01_clean_roundtrip` | clean encode/decode |
| `ecc_mode.single_bit` | sc02 | `test_sc02_single_bit_flip` | 1-bit data flip |
| `ecc_mode.single_symbol` | sc03 | `test_sc03_single_symbol_error` | 1-symbol data corruption |
| `ecc_mode.double_symbol` | sc04 | `test_sc04_double_symbol_error` | uncorrectable 2-symbol |
| `ecc_mode.ecc_parity_bit` | sc05 | `test_sc05_ecc_bit_flip` | check-symbol bit flip |

## Open issues

- Extend formal to cover single-symbol correction invariants at bounded depth.
- Add CSR block when runtime ECC policy knobs are needed.
