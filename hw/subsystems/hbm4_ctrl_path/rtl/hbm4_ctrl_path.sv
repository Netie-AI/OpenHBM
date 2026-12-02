// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// hbm4_ctrl_path -- Phase-1 controller-path subsystem (H07).
//
// H07-02: refresh_mgr + tREFI tick path (see below).
// H07-03: addr_map + ecc real instances on this path.
//
// Cycle narrative (integration refresh path):
//   1) u_trefi_ctrl publishes trefi_cycles from temp_celsius_i.
//   2) Each rising edge, trefi_cnt counts; on wrap, pulse trefw_tick for
//      one cycle into refresh_mgr.trefw_tick_i.
//   3) act_*_i (from future bank machine / ctrl bind) feed PRAC.
//   4) refresh_mgr.drfm_pending_o is the integration DRFM request
//      (drfm_req_o); ack returns on drfm_ack_i.
//
// Cycle narrative (addr_map -- request decode path):
//   1) Parent presents SA + op on req_* when req_valid_i.
//   2) u_addr_map maps SA -> PA in one cycle (registered rsp).
//   3) Parent consumes rsp_pa_o / rsp_op_o when rsp_valid_o.
//   CSR region table is flat cfg_* (same as leaf); no second bus.
//
// Cycle narrative (ecc -- err / datapath sidebands):
//   1) Parent presents 128b data_i + 16b ecc_i (write encode / read check).
//   2) u_ecc registers, runs encode+decode, drives data_o / ecc_o /
//      syndrome_o / ce_o / ue_o (ctrl-facing ecc_ce / ecc_ue surface).
//   3) ecc_err_bank_o / ecc_err_addr_o are parent-supplied RAS location
//      tags (passthrough); codec has no bank/row ports.
//
// RFC 0003 honesty: ctrl AXI W/R datapath remains stubbed (fabricated
// rdata, dfi_wrdata held 0). This top hosts real addr_map + ecc instances
// for Phase-1 integration; it does NOT claim memory-accurate ChipKill
// datapath or H08 E2E / compliance.
//
// Leaf hbm4_ctrl still has a LEGACY 240-cycle DRFM smoke timer for leaf
// cocotb; that stub is not the integration-top request path and must not
// be OR'd with drfm_req_o here (dual-drive).
`default_nettype none
`timescale 1ns/1ps

module hbm4_ctrl_path
  import addr_map_pkg::*;
#(
    // Honesty: 0 once addr_map + ecc are instantiated (H07-03).
    parameter bit NOT_YET_WIRED = 1'b0,
    parameter int unsigned PracThresh = 1024
) (
    input  logic        clk_i,
    input  logic        rst_ni,

    // Same temp / tREFI surface as hbm4_ctrl channel (hbm4_ctrl_trefi_ctrl).
    input  logic [7:0]  temp_celsius_i,
    output logic [15:0] trefi_cycles_o,

    // Activation events for PRAC (parent / future ctrl bind).
    input  logic        act_valid_i,
    input  logic [1:0]  act_bg_i,
    input  logic [1:0]  act_ba_i,
    input  logic [16:0] act_row_i,

    input  logic        credit_release_i,

    // DRFM vocabulary shared with ctrl (req/ack); integration source =
    // refresh_mgr, not the leaf 240-cycle stub.
    output logic        drfm_req_o,
    input  logic        drfm_ack_i,
    output logic [1:0]  drfm_target_bg_o,
    output logic [1:0]  drfm_target_ba_o,
    output logic [16:0] drfm_target_row_o,
    output logic        prac_overflow_alert_o,

    // ---- addr_map: AXI/request decode path (SA -> PA) ----
    input  logic                  am_req_valid_i,
    output logic                  am_req_ready_o,
    input  logic [SaW-1:0]        am_req_sa_i,
    input  op_e                   am_req_op_i,
    output logic                  am_rsp_valid_o,
    input  logic                  am_rsp_ready_i,
    output pa_t                   am_rsp_pa_o,
    output op_e                   am_rsp_op_o,
    output logic                  am_rsp_region_hit_o,
    input  logic                  am_cfg_we_i,
    input  logic [3:0]            am_cfg_idx_i,
    input  region_t               am_cfg_wdata_i,
    input  logic                  am_cfg_commit_i,
    input  mode_e                 am_cfg_default_mode_i,

    // ---- ecc: data / err sidebands (ctrl ecc_* surface) ----
    input  logic [127:0]          ecc_data_i,
    input  logic [15:0]           ecc_check_i,
    output logic [127:0]          ecc_data_o,
    output logic [15:0]           ecc_check_o,
    output logic [15:0]           ecc_syndrome_o,
    // Ctrl-facing CE/UE (bind to hbm4_ctrl.ecc_ce_i / ecc_ue_i).
    output logic                  ecc_ce_o,
    output logic                  ecc_ue_o,
    // RAS location tags for ctrl ecc_err_*_i (parent supplies; not from codec).
    input  logic [3:0]            ecc_err_bank_i,
    input  logic [15:0]           ecc_err_addr_i,
    output logic [3:0]            ecc_err_bank_o,
    output logic [15:0]           ecc_err_addr_o
);

  // verilog_lint: waive unused-parameter -- honesty flag after H07-03 wire
  logic unused_not_yet_wired;
  assign unused_not_yet_wired = NOT_YET_WIRED;

  // -------------------------------------------------------------------------
  // tREFI + refresh_mgr (H07-02)
  // -------------------------------------------------------------------------
  logic [15:0] trefi_cycles;

  hbm4_ctrl_trefi_ctrl u_trefi_ctrl (
      .clk_i          (clk_i),
      .rst_ni         (rst_ni),
      .temp_celsius_i (temp_celsius_i),
      .trefi_cycles_o (trefi_cycles),
      .temp_band_o    ()
  );

  assign trefi_cycles_o = trefi_cycles;

  // tREFI-period countdown -> one-cycle tick into refresh_mgr.trefw_tick_i.
  // Equivalent timing input: period sourced from ctrl tREFI, not a second
  // hardcoded timer. Full tREFW multi-tREFI scaler is out of H07-02 scope.
  logic [15:0] trefi_cnt_q;
  logic        trefw_tick;

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_trefi_tick
    if (!rst_ni) begin
      trefi_cnt_q <= '0;
      trefw_tick  <= 1'b0;
    end else begin
      if ((trefi_cycles == 16'd0) || (trefi_cnt_q >= (trefi_cycles - 16'd1))) begin
        trefi_cnt_q <= '0;
        trefw_tick  <= 1'b1;
      end else begin
        trefi_cnt_q <= trefi_cnt_q + 16'd1;
        trefw_tick  <= 1'b0;
      end
    end
  end

  refresh_mgr #(
      .PracThresh (PracThresh)
  ) u_refresh_mgr (
      .clk_i                 (clk_i),
      .rst_ni                (rst_ni),
      .act_valid_i           (act_valid_i),
      .act_bg_i              (act_bg_i),
      .act_ba_i              (act_ba_i),
      .act_row_i             (act_row_i),
      .trefw_tick_i          (trefw_tick),
      .credit_release_i      (credit_release_i),
      .drfm_pending_o        (drfm_req_o),
      .drfm_target_bg_o      (drfm_target_bg_o),
      .drfm_target_ba_o      (drfm_target_ba_o),
      .drfm_target_row_o     (drfm_target_row_o),
      .drfm_ack_i            (drfm_ack_i),
      .prac_overflow_alert_o (prac_overflow_alert_o)
  );

  // -------------------------------------------------------------------------
  // addr_map (H07-03) -- request decode path
  // -------------------------------------------------------------------------
  addr_map u_addr_map (
      .clk_i              (clk_i),
      .rst_ni             (rst_ni),
      .req_valid_i        (am_req_valid_i),
      .req_ready_o        (am_req_ready_o),
      .req_sa_i           (am_req_sa_i),
      .req_op_i           (am_req_op_i),
      .rsp_valid_o        (am_rsp_valid_o),
      .rsp_ready_i        (am_rsp_ready_i),
      .rsp_pa_o           (am_rsp_pa_o),
      .rsp_op_o           (am_rsp_op_o),
      .rsp_region_hit_o   (am_rsp_region_hit_o),
      .cfg_we_i           (am_cfg_we_i),
      .cfg_idx_i          (am_cfg_idx_i),
      .cfg_wdata_i        (am_cfg_wdata_i),
      .cfg_commit_i       (am_cfg_commit_i),
      .cfg_default_mode_i (am_cfg_default_mode_i)
  );

  // -------------------------------------------------------------------------
  // ecc (H07-03) -- codec + ctrl-facing CE/UE sidebands
  // -------------------------------------------------------------------------
  ecc u_ecc (
      .clk_i      (clk_i),
      .rst_ni     (rst_ni),
      .data_i     (ecc_data_i),
      .ecc_i      (ecc_check_i),
      .data_o     (ecc_data_o),
      .ecc_o      (ecc_check_o),
      .syndrome_o (ecc_syndrome_o),
      .ce_o       (ecc_ce_o),
      .ue_o       (ecc_ue_o)
  );

  // Location tags for RAS log: parent / future bind from transaction context
  // (e.g. am_rsp_pa_o.ba / .row). Not silent CE/UE -- those come from u_ecc.
  assign ecc_err_bank_o = ecc_err_bank_i;
  assign ecc_err_addr_o = ecc_err_addr_i;

endmodule : hbm4_ctrl_path
