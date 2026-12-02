// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// BMC wrapper: under async reset the registered BFM surface is idle/NOP;
// ACT CA encodes to DFI_ACT one cycle later. No package import (sv2v-flat).
`default_nettype none
`timescale 1ns/1ps

module hbm4_phy_shim_reset_idle_wrapper;
  // Widths match hbm4_ctrl_dfi_pkg (H02 freeze); FQN avoided so this file
  // has zero `import` (CLAUDE.md / docs/formal/SCHEME.md).
  localparam int unsigned ADDR_W = 10;
  localparam int unsigned DATA_W = 128;
  localparam int unsigned BG_W   = 2;
  localparam int unsigned BA_W   = 2;
  localparam logic [2:0]  CMD_NOP = 3'b111;
  localparam logic [2:0]  CMD_ACT = 3'b011;

  logic                  clk_i;
  logic                  rst_ni;

  logic [ADDR_W-1:0]     dfi_address_i;
  logic                  dfi_ras_n_i;
  logic                  dfi_cas_n_i;
  logic                  dfi_we_n_i;
  logic                  dfi_cs_n_i;
  logic [BG_W-1:0]       dfi_bank_group_i;
  logic [BA_W-1:0]       dfi_bank_i;
  logic                  dfi_cke_i;
  logic                  dfi_reset_n_i;

  logic [DATA_W-1:0]     dfi_wrdata_i;
  logic [DATA_W/8-1:0]   dfi_wrdata_mask_i;
  logic                  dfi_wrdata_en_i;
  logic                  dfi_wrdata_ack_o;

  logic [DATA_W-1:0]     dfi_rddata_o;
  logic                  dfi_rddata_valid_o;
  logic                  dfi_rddata_en_i;

  logic                  dfi_ctrlupd_req_i;
  logic                  dfi_ctrlupd_ack_o;
  logic                  dfi_phyupd_req_o;
  logic                  dfi_phyupd_ack_i;

  logic                  dfi_lp_ctrl_req_i;
  logic [3:0]            dfi_lp_ctrl_wakeup_i;
  logic                  dfi_lp_ctrl_ack_o;
  logic                  dfi_lp_data_req_i;
  logic                  dfi_lp_data_ack_o;

  logic                  bfm_tick_o;
  logic                  bfm_cmd_valid_o;
  logic [2:0]            bfm_cmd_o;
  logic [BG_W-1:0]       bfm_bg_o;
  logic [BA_W-1:0]       bfm_ba_o;
  logic [ADDR_W-1:0]     bfm_addr_o;
  logic                  bfm_wrdata_valid_o;
  logic [DATA_W-1:0]     bfm_wrdata_o;
  logic [DATA_W/8-1:0]   bfm_wrdata_mask_o;

`ifndef OPENHBM_FPV
  initial begin : g_clk_gen
    clk_i = 1'b0;
    forever #5 clk_i = ~clk_i;
  end
`endif

  hbm4_phy_shim dut (
      .clk_i              (clk_i),
      .rst_ni             (rst_ni),
      .dfi_address_i      (dfi_address_i),
      .dfi_ras_n_i        (dfi_ras_n_i),
      .dfi_cas_n_i        (dfi_cas_n_i),
      .dfi_we_n_i         (dfi_we_n_i),
      .dfi_cs_n_i         (dfi_cs_n_i),
      .dfi_bank_group_i   (dfi_bank_group_i),
      .dfi_bank_i         (dfi_bank_i),
      .dfi_cke_i          (dfi_cke_i),
      .dfi_reset_n_i      (dfi_reset_n_i),
      .dfi_wrdata_i       (dfi_wrdata_i),
      .dfi_wrdata_mask_i  (dfi_wrdata_mask_i),
      .dfi_wrdata_en_i    (dfi_wrdata_en_i),
      .dfi_wrdata_ack_o   (dfi_wrdata_ack_o),
      .dfi_rddata_o       (dfi_rddata_o),
      .dfi_rddata_valid_o (dfi_rddata_valid_o),
      .dfi_rddata_en_i    (dfi_rddata_en_i),
      .dfi_ctrlupd_req_i  (dfi_ctrlupd_req_i),
      .dfi_ctrlupd_ack_o  (dfi_ctrlupd_ack_o),
      .dfi_phyupd_req_o   (dfi_phyupd_req_o),
      .dfi_phyupd_ack_i   (dfi_phyupd_ack_i),
      .dfi_lp_ctrl_req_i  (dfi_lp_ctrl_req_i),
      .dfi_lp_ctrl_wakeup_i(dfi_lp_ctrl_wakeup_i),
      .dfi_lp_ctrl_ack_o  (dfi_lp_ctrl_ack_o),
      .dfi_lp_data_req_i  (dfi_lp_data_req_i),
      .dfi_lp_data_ack_o  (dfi_lp_data_ack_o),
      .bfm_tick_o         (bfm_tick_o),
      .bfm_cmd_valid_o    (bfm_cmd_valid_o),
      .bfm_cmd_o          (bfm_cmd_o),
      .bfm_bg_o           (bfm_bg_o),
      .bfm_ba_o           (bfm_ba_o),
      .bfm_addr_o         (bfm_addr_o),
      .bfm_wrdata_valid_o (bfm_wrdata_valid_o),
      .bfm_wrdata_o       (bfm_wrdata_o),
      .bfm_wrdata_mask_o  (bfm_wrdata_mask_o)
  );

`ifndef OPENHBM_FPV
  initial begin : g_boot
    rst_ni = 1'b0;
    dfi_cs_n_i = 1'b1;
    dfi_ras_n_i = 1'b1;
    dfi_cas_n_i = 1'b1;
    dfi_we_n_i = 1'b1;
    dfi_cke_i = 1'b1;
    dfi_reset_n_i = 1'b1;
    dfi_address_i = '0;
    dfi_bank_group_i = '0;
    dfi_bank_i = '0;
    dfi_wrdata_i = '0;
    dfi_wrdata_mask_i = '0;
    dfi_wrdata_en_i = 1'b0;
    dfi_rddata_en_i = 1'b0;
    dfi_ctrlupd_req_i = 1'b0;
    dfi_phyupd_ack_i = 1'b0;
    dfi_lp_ctrl_req_i = 1'b0;
    dfi_lp_ctrl_wakeup_i = '0;
    dfi_lp_data_req_i = 1'b0;
    @(posedge clk_i);
    @(posedge clk_i);
    rst_ni = 1'b1;
  end
`else
  initial rst_ni = 1'b0;
`endif

`ifndef SYNTHESIS
  // Async-reset holds registered BFM surface at idle/NOP.
  a_reset_idle_nop : assert property (
      @(posedge clk_i)
      !rst_ni |-> (bfm_cmd_o == CMD_NOP && bfm_cmd_valid_o == 1'b0 &&
                   bfm_tick_o == 1'b0)
  );

  // ACT CA on a selected beat becomes DFI_ACT + valid one cycle later.
  a_act_decode : assert property (
      @(posedge clk_i) disable iff (!rst_ni)
      (!dfi_cs_n_i && !dfi_ras_n_i && dfi_cas_n_i && dfi_we_n_i)
      |=> (bfm_cmd_o == CMD_ACT && bfm_cmd_valid_o == 1'b1)
  );
`endif

endmodule : hbm4_phy_shim_reset_idle_wrapper

`default_nettype wire
