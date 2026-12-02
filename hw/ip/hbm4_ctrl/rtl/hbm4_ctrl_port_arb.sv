// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Dual-port QoS admission (host Port-0 vs LPU Port-1).
// Contends via qos_class_e priority + same-class DWRR (QosW0..QosW3).
// Loser is backpressured (*ready low). Forbidden: silent overwrite / stomp
// of an accepted in-flight core_req beat into the shared bank path (F8).
//
// After a port is admitted (valid&&ready), the arb locks both ports until
// the matching RD/WR cmd_fire for that beat -- so a second port cannot
// steal completion routing or overwrite the outstanding slot.
//
`default_nettype none
`timescale 1ns/1ps

module hbm4_ctrl_port_arb #(
    parameter int unsigned P_ROW_W = hbm4_ctrl_pkg::ROW_W,
    parameter int unsigned P_COL_W = hbm4_ctrl_pkg::COL_W
) (
    input  logic                          clk_i,
    input  logic                          rst_ni,

    input  logic                          host_valid_i,
    input  hbm4_ctrl_pkg::bank_addr_t     host_bank_i,
    input  logic [P_ROW_W-1:0]            host_row_i,
    input  logic [P_COL_W-1:0]            host_col_i,
    input  logic                          host_we_i,
    input  logic [1:0]                    host_qos_i,
    output logic                          host_ready_o,

    input  logic                          lpu_valid_i,
    input  hbm4_ctrl_pkg::bank_addr_t     lpu_bank_i,
    input  logic [P_ROW_W-1:0]            lpu_row_i,
    input  logic [P_COL_W-1:0]            lpu_col_i,
    input  logic                          lpu_we_i,
    input  logic [1:0]                    lpu_qos_i,
    output logic                          lpu_ready_o,

    output logic                          req_valid_o,
    output hbm4_ctrl_pkg::bank_addr_t     req_bank_o,
    output logic [P_ROW_W-1:0]            req_row_o,
    output logic [P_COL_W-1:0]            req_col_o,
    output logic                          req_we_o,
    output logic [1:0]                    req_qos_o,
    input  logic                          req_ready_i,

    input  logic                          sched_cmd_valid_i,
    input  hbm4_ctrl_pkg::cmd_e           sched_cmd_i,
    input  hbm4_ctrl_pkg::bank_addr_t     sched_cmd_bank_i,

    // Sticky last-granted port for cmd_fire completion routing
    output logic                          grant_is_host_o
);

  import hbm4_ctrl_pkg::*;

  logic [7:0]     deficit_host_q;
  logic [7:0]     deficit_lpu_q;
  logic           grant_is_host_q;
  logic           inflight_q;
  bank_addr_t     inflight_bank_q;
  logic           inflight_we_q;
  logic           grant_host;
  logic           same_class;
  logic           prefer_host;
  logic           admit_ok;
  logic           beat_done;

  function automatic logic [7:0] qos_weight(logic [1:0] cls);
    unique case (qos_class_e'(cls))
      QOS_P0: qos_weight = 8'(QosW0);
      QOS_P1: qos_weight = 8'(QosW1);
      QOS_P2: qos_weight = 8'(QosW2);
      default: qos_weight = 8'(QosW3);
    endcase
  endfunction

  assign beat_done = inflight_q && sched_cmd_valid_i &&
      (sched_cmd_bank_i == inflight_bank_q) &&
      ((inflight_we_q && (sched_cmd_i == WR)) ||
       (!inflight_we_q && (sched_cmd_i == RD)));

  // Class priority: lower enum = higher priority (P0 > P1 > P2 > P3).
  // Same class: DWRR between ports using QosW*; never dual-grant.
  always_comb begin : g_pick
    prefer_host = 1'b1;
    same_class  = 1'b0;
    if (host_valid_i && lpu_valid_i) begin
      if (host_qos_i < lpu_qos_i) begin
        prefer_host = 1'b1;
      end else if (lpu_qos_i < host_qos_i) begin
        prefer_host = 1'b0;
      end else begin
        same_class = 1'b1;
        if (deficit_host_q != 8'd0) begin
          prefer_host = 1'b1;
        end else if (deficit_lpu_q != 8'd0) begin
          prefer_host = 1'b0;
        end else begin
          prefer_host = 1'b1;
        end
      end
    end else if (lpu_valid_i && !host_valid_i) begin
      prefer_host = 1'b0;
    end
    grant_host = prefer_host && host_valid_i;
  end

  assign admit_ok = !inflight_q;

  always_comb begin : g_mux
    req_valid_o  = 1'b0;
    req_bank_o   = '0;
    req_row_o    = '0;
    req_col_o    = '0;
    req_we_o     = 1'b0;
    req_qos_o    = host_qos_i;
    host_ready_o = 1'b0;
    lpu_ready_o  = 1'b0;

    if (admit_ok) begin
      if (grant_host) begin
        req_valid_o  = host_valid_i;
        req_bank_o   = host_bank_i;
        req_row_o    = host_row_i;
        req_col_o    = host_col_i;
        req_we_o     = host_we_i;
        req_qos_o    = host_qos_i;
        host_ready_o = req_ready_i;
        lpu_ready_o  = 1'b0;
      end else if (lpu_valid_i) begin
        req_valid_o  = lpu_valid_i;
        req_bank_o   = lpu_bank_i;
        req_row_o    = lpu_row_i;
        req_col_o    = lpu_col_i;
        req_we_o     = lpu_we_i;
        req_qos_o    = lpu_qos_i;
        host_ready_o = 1'b0;
        lpu_ready_o  = req_ready_i;
      end
    end
  end

  assign grant_is_host_o = grant_is_host_q;

  logic [7:0] deficit_host_n;
  logic [7:0] deficit_lpu_n;
  logic       grant_is_host_n;
  logic       inflight_n;
  bank_addr_t inflight_bank_n;
  logic       inflight_we_n;

  always_comb begin : g_next
    deficit_host_n  = deficit_host_q;
    deficit_lpu_n   = deficit_lpu_q;
    grant_is_host_n = grant_is_host_q;
    inflight_n      = inflight_q;
    inflight_bank_n = inflight_bank_q;
    inflight_we_n   = inflight_we_q;

    if (host_valid_i && lpu_valid_i && same_class && !inflight_q &&
        (deficit_host_q == 8'd0) && (deficit_lpu_q == 8'd0)) begin
      deficit_host_n = qos_weight(host_qos_i);
      deficit_lpu_n  = qos_weight(lpu_qos_i);
    end

    if (host_valid_i && host_ready_o) begin
      grant_is_host_n = 1'b1;
      inflight_n      = 1'b1;
      inflight_bank_n = host_bank_i;
      inflight_we_n   = host_we_i;
      if (same_class && (deficit_host_n != 8'd0)) begin
        deficit_host_n = deficit_host_n - 8'd1;
      end
    end else if (lpu_valid_i && lpu_ready_o) begin
      grant_is_host_n = 1'b0;
      inflight_n      = 1'b1;
      inflight_bank_n = lpu_bank_i;
      inflight_we_n   = lpu_we_i;
      if (same_class && (deficit_lpu_n != 8'd0)) begin
        deficit_lpu_n = deficit_lpu_n - 8'd1;
      end
    end

    if (beat_done) begin
      inflight_n = 1'b0;
    end
  end

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_regs
    if (!rst_ni) begin
      deficit_host_q  <= 8'(QosW0);
      deficit_lpu_q   <= 8'(QosW0);
      grant_is_host_q <= 1'b1;
      inflight_q      <= 1'b0;
      inflight_bank_q <= '0;
      inflight_we_q   <= 1'b0;
    end else begin
      deficit_host_q  <= deficit_host_n;
      deficit_lpu_q   <= deficit_lpu_n;
      grant_is_host_q <= grant_is_host_n;
      inflight_q      <= inflight_n;
      inflight_bank_q <= inflight_bank_n;
      inflight_we_q   <= inflight_we_n;
    end
  end

`ifndef SYNTHESIS
  // F8 anti-stomp: never dual-admit both ports into the single bank-path slot.
  assert property (@(posedge clk_i) disable iff (!rst_ni)
      !(host_valid_i && lpu_valid_i && host_ready_o && lpu_ready_o))
    else $error("hbm4_ctrl_port_arb: dual-ready stomp (overwrite-queue ban)");

  // F8: while a beat is outstanding, both ready must stay low (no overwrite).
  assert property (@(posedge clk_i) disable iff (!rst_ni)
      inflight_q |-> (!host_ready_o && !lpu_ready_o))
    else $error("hbm4_ctrl_port_arb: ready during inflight (stomp)");
`endif

endmodule : hbm4_ctrl_port_arb
