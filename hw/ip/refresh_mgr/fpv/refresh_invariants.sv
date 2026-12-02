// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Lightweight formal wrapper: credit upper-bound only (no liveness assumptions).
`default_nettype none
`timescale 1ns/1ps

module refresh_mgr_invariants_wrapper;
  import refresh_mgr_pkg::*;

  localparam int unsigned FormalK = 8;
  localparam int unsigned FormalThresh = 8;
  localparam int unsigned FormalCredMax = 2;

  logic clk_i;
  logic rst_ni;
  logic act_valid_i;
  logic [BgW-1:0] act_bg_i;
  logic [BaW-1:0] act_ba_i;
  logic [RowW-1:0] act_row_i;
  logic trefw_tick_i;
  logic credit_release_i;
  logic drfm_pending_o;
  logic [BgW-1:0] drfm_target_bg_o;
  logic [BaW-1:0] drfm_target_ba_o;
  logic [RowW-1:0] drfm_target_row_o;
  logic drfm_ack_i;
  logic prac_overflow_alert_o;

`ifdef OPENHBM_FPV
  initial clk_i = 1'b0;
  always #5 clk_i = ~clk_i;

  initial begin
    rst_ni = 1'b0;
    #20;
    rst_ni = 1'b1;
  end
`endif

  refresh_mgr #(
      .PracThresh(FormalThresh),
      .PracTopK  (FormalK),
      .NumBanks  (4),
      .CreditMax (FormalCredMax),
      .RowW      (RowW),
      .BgW       (BgW),
      .BaW       (BaW),
      .CountW    (CountW)
  ) dut (
      .clk_i(clk_i),
      .rst_ni(rst_ni),
      .act_valid_i(act_valid_i),
      .act_bg_i(act_bg_i),
      .act_ba_i(act_ba_i),
      .act_row_i(act_row_i),
      .trefw_tick_i(trefw_tick_i),
      .credit_release_i(credit_release_i),
      .drfm_pending_o(drfm_pending_o),
      .drfm_target_bg_o(drfm_target_bg_o),
      .drfm_target_ba_o(drfm_target_ba_o),
      .drfm_target_row_o(drfm_target_row_o),
      .drfm_ack_i(drfm_ack_i),
      .prac_overflow_alert_o(prac_overflow_alert_o)
  );

endmodule : refresh_mgr_invariants_wrapper
