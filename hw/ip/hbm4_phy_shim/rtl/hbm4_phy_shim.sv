// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// hbm4_phy_shim -- DFI subset (H02 freeze) -> DRAMsim4 BFM/DPI vocabulary.
// Adopts hbm4_ctrl_dfi_pkg widths; does not relocate the package.
//
// Cycle narrative (rising-edge, single channel, YAGNI stub datapath):
//   1) Sample DFI CA / cmd pins from ctrl (shim view: former *_o are *_i).
//   2) If dfi_cs_n_i==1 -> BFM NOP/idle. Else decode {ras,cas,we} into
//      dfi_cmd_e (ACT/RD/WR/PRE/REF/NOP) per hbm4_ctrl_dfi_pkg comments.
//   3) Register BFM-facing cmd + bg/ba/addr (+ wrdata capture on WR).
//   4) Datapath honesty (RFC 0003): dfi_rddata_* stay idle/'0; wrdata_ack
//      mirrors wrdata_en; update/LP sidebands are pass-through stubs.
//   5) TB / H06-03 drives dramsim4_tick + cmd_act/rd/wr/pre from BFM outs;
//      ch/pch default to 0 (no multi-channel top here).
`default_nettype none
`timescale 1ns/1ps

module hbm4_phy_shim (
    input  logic                                        clk_i,
    input  logic                                        rst_ni,

    // Command / CA (from ctrl DFI outs)
    input  logic [hbm4_ctrl_dfi_pkg::DFI_ADDR_W-1:0]    dfi_address_i,
    input  logic                                        dfi_ras_n_i,
    input  logic                                        dfi_cas_n_i,
    input  logic                                        dfi_we_n_i,
    input  logic                                        dfi_cs_n_i,
    input  logic [hbm4_ctrl_dfi_pkg::DFI_BG_W-1:0]      dfi_bank_group_i,
    input  logic [hbm4_ctrl_dfi_pkg::DFI_BANK_W-1:0]    dfi_bank_i,
    input  logic                                        dfi_cke_i,
    input  logic                                        dfi_reset_n_i,

    // Write data (from ctrl)
    input  logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0]    dfi_wrdata_i,
    input  logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W/8-1:0]  dfi_wrdata_mask_i,
    input  logic                                        dfi_wrdata_en_i,
    output logic                                        dfi_wrdata_ack_o,

    // Read data (to ctrl) -- stub idle per RFC 0003
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0]    dfi_rddata_o,
    output logic                                        dfi_rddata_valid_o,
    input  logic                                        dfi_rddata_en_i,

    // Update
    input  logic                                        dfi_ctrlupd_req_i,
    output logic                                        dfi_ctrlupd_ack_o,
    output logic                                        dfi_phyupd_req_o,
    input  logic                                        dfi_phyupd_ack_i,

    // Low-power (bridge subset)
    input  logic                                        dfi_lp_ctrl_req_i,
    input  logic [3:0]                                  dfi_lp_ctrl_wakeup_i,
    output logic                                        dfi_lp_ctrl_ack_o,
    input  logic                                        dfi_lp_data_req_i,
    output logic                                        dfi_lp_data_ack_o,

    // BFM / DPI-facing vocabulary (H05: tick + ACT/RD/WR/PRE)
    output logic                                        bfm_tick_o,
    output logic                                        bfm_cmd_valid_o,
    output hbm4_ctrl_dfi_pkg::dfi_cmd_e                 bfm_cmd_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_BG_W-1:0]      bfm_bg_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_BANK_W-1:0]    bfm_ba_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_ADDR_W-1:0]    bfm_addr_o,
    output logic                                        bfm_wrdata_valid_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W-1:0]    bfm_wrdata_o,
    output logic [hbm4_ctrl_dfi_pkg::DFI_DATA_W/8-1:0]  bfm_wrdata_mask_o
);

  // Combinational decode of DFI CA into dfi_cmd_e.
  // Encoding matches pkg comments: {ras_n, cas_n, we_n}.
  // No `import` -- yosys cannot parse import; use FQN (CLAUDE.md formal note).
  hbm4_ctrl_dfi_pkg::dfi_cmd_e cmd_dec;
  logic                        cmd_sel;

  always_comb begin : g_cmd_decode
    cmd_sel = ~dfi_cs_n_i;
    cmd_dec = hbm4_ctrl_dfi_pkg::DFI_NOP;
    if (cmd_sel) begin
      unique case ({dfi_ras_n_i, dfi_cas_n_i, dfi_we_n_i})
        3'b011:  cmd_dec = hbm4_ctrl_dfi_pkg::DFI_ACT;
        3'b101:  cmd_dec = hbm4_ctrl_dfi_pkg::DFI_RD;
        3'b100:  cmd_dec = hbm4_ctrl_dfi_pkg::DFI_WR;
        3'b010:  cmd_dec = hbm4_ctrl_dfi_pkg::DFI_PRE;
        3'b001:  cmd_dec = hbm4_ctrl_dfi_pkg::DFI_REF;
        3'b111:  cmd_dec = hbm4_ctrl_dfi_pkg::DFI_NOP;
        default: cmd_dec = hbm4_ctrl_dfi_pkg::DFI_NOP;
      endcase
    end
  end

  // Registered BFM surface -- one clk after DFI beat for TB/DPI sampling.
  always_ff @(posedge clk_i or negedge rst_ni) begin : g_bfm_reg
    if (!rst_ni) begin
      bfm_tick_o         <= 1'b0;
      bfm_cmd_valid_o    <= 1'b0;
      bfm_cmd_o          <= hbm4_ctrl_dfi_pkg::DFI_NOP;
      bfm_bg_o           <= '0;
      bfm_ba_o           <= '0;
      bfm_addr_o         <= '0;
      bfm_wrdata_valid_o <= 1'b0;
      bfm_wrdata_o       <= '0;
      bfm_wrdata_mask_o  <= '0;
    end else begin
      // Each out-of-reset cycle is one BFM tick opportunity (dramsim4_tick).
      bfm_tick_o      <= dfi_cke_i & dfi_reset_n_i;
      bfm_cmd_o       <= cmd_dec;
      bfm_cmd_valid_o <= cmd_sel && (cmd_dec != hbm4_ctrl_dfi_pkg::DFI_NOP);
      bfm_bg_o        <= dfi_bank_group_i;
      bfm_ba_o        <= dfi_bank_i;
      bfm_addr_o      <= dfi_address_i;
      // Capture write payload when ctrl asserts wrdata_en (may co-cycle with WR).
      bfm_wrdata_valid_o <= dfi_wrdata_en_i;
      if (dfi_wrdata_en_i) begin
        bfm_wrdata_o      <= dfi_wrdata_i;
        bfm_wrdata_mask_o <= dfi_wrdata_mask_i;
      end
    end
  end

  // DFI return / sideband stubs (combinational honesty, RFC 0003).
  always_comb begin : g_dfi_stubs
    dfi_wrdata_ack_o   = dfi_wrdata_en_i;
    dfi_rddata_o       = '0;
    dfi_rddata_valid_o = 1'b0;
    // Echo ctrlupd so the bridge FSM can complete without a real PHY.
    dfi_ctrlupd_ack_o  = dfi_ctrlupd_req_i;
    dfi_phyupd_req_o   = 1'b0;
    dfi_lp_ctrl_ack_o  = 1'b0;
    dfi_lp_data_ack_o  = 1'b0;
  end

  // Silence unused inputs (no training / LP / phyupd path in v0).
  logic unused_sidebands;
  always_comb begin : g_unused
    unused_sidebands = dfi_rddata_en_i | dfi_phyupd_ack_i |
                       dfi_lp_ctrl_req_i | (|dfi_lp_ctrl_wakeup_i) |
                       dfi_lp_data_req_i;
  end

endmodule : hbm4_phy_shim

`default_nettype wire
