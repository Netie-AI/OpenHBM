// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Bounded safety wrapper: after reset, DUT is idle; ack does not propagate X.
`default_nettype none
`timescale 1ns/1ps

module refresh_mgr_safety_wrapper;
  import refresh_mgr_pkg::*;

  localparam int unsigned FormalK = 8;
  localparam int unsigned FormalThresh = 8;
  localparam int unsigned FormalCredMax = 2;

  logic clk_i;
  logic rst_ni;

  logic                act_valid_i;
  logic [BgW-1:0]      act_bg_i;
  logic [BaW-1:0]      act_ba_i;
  logic [RowW-1:0]     act_row_i;
  logic                trefw_tick_i;
  logic                credit_release_i;

  logic                drfm_pending_o;
  logic [BgW-1:0]      drfm_target_bg_o;
  logic [BaW-1:0]      drfm_target_ba_o;
  logic [RowW-1:0]     drfm_target_row_o;
  logic                drfm_ack_i;

  logic                prac_overflow_alert_o;

`ifndef OPENHBM_FPV
  initial begin : g_clk_gen
    clk_i = 1'b0;
    forever #5 clk_i = ~clk_i;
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
      .clk_i                 (clk_i),
      .rst_ni                (rst_ni),
      .act_valid_i           (act_valid_i),
      .act_bg_i              (act_bg_i),
      .act_ba_i              (act_ba_i),
      .act_row_i             (act_row_i),
      .trefw_tick_i          (trefw_tick_i),
      .credit_release_i      (credit_release_i),
      .drfm_pending_o        (drfm_pending_o),
      .drfm_target_bg_o      (drfm_target_bg_o),
      .drfm_target_ba_o      (drfm_target_ba_o),
      .drfm_target_row_o     (drfm_target_row_o),
      .drfm_ack_i            (drfm_ack_i),
      .prac_overflow_alert_o(prac_overflow_alert_o)
  );

`ifndef OPENHBM_FPV
  initial begin : g_boot
    rst_ni = 1'b0;
    @(posedge clk_i);
    @(posedge clk_i);
    rst_ni = 1'b1;
  end
`else
  initial rst_ni = 1'b0;
`endif

`ifndef SYNTHESIS
  a_idle_after_reset : assert property (
      @(posedge clk_i) disable iff (!rst_ni)
        !drfm_pending_o);

  a_no_x_on_ack : assert property (
      @(posedge clk_i) disable iff (!rst_ni)
        drfm_ack_i |-> (!$isunknown(drfm_pending_o) &&
                         !$isunknown(drfm_target_bg_o) &&
                         !$isunknown(drfm_target_ba_o) &&
                         !$isunknown(drfm_target_row_o)));
`endif

endmodule : refresh_mgr_safety_wrapper
