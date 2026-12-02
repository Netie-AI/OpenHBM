// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// lpu_mesh_top -- MVP mesh of N_TILE>=2 lpu_stub_master tiles (H10-03).
// Generate fabric + YAGNI edge mux to one Port-1 AXI master bundle (`lpu_*`).
// Default N_TILE=2. Not 16-tile. Not TileLink-C. Not RedMulE.
// F8: non-edge tiles stall (ready low) -- no silent overwrite between tiles.
//
// Cycle narrative (edge path):
//   Soft cmd to tile EDGE_TILE -> stub master AXI -> edge mux -> Port-1 attach.
//   Other tiles elaborate and accept soft cmds but AXI ready stays low until
//   EDGE_TILE is changed (param); stall / backpressure only.
`default_nettype none
`timescale 1ns/1ps

module lpu_mesh_top #(
    parameter int unsigned N_TILE       = 2,  // MVP default >=2; production 16 deferred
    parameter int unsigned EDGE_TILE    = 0,  // which tile drives Port-1 edge
    parameter int unsigned P_AXI_ID_W   = hbm4_ctrl_pkg::AXI_ID_W,
    parameter int unsigned P_AXI_ADDR_W = hbm4_ctrl_pkg::AXI_ADDR_W,
    parameter int unsigned P_AXI_DATA_W = hbm4_ctrl_pkg::AXI_DATA_W
) (
    input  logic                        clk_i,
    input  logic                        rst_ni,

    // Per-tile soft command / response (TB or H10-04)
    input  logic                        cmd_valid_i [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic                        cmd_ready_o [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                        cmd_we_i    [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [P_AXI_ID_W-1:0]       cmd_id_i    [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [P_AXI_ADDR_W-1:0]     cmd_addr_i  [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [P_AXI_DATA_W-1:0]     cmd_wdata_i [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [P_AXI_DATA_W/8-1:0]   cmd_wstrb_i [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic [3:0]                  cmd_qos_i   [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    output logic                        rsp_valid_o [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    input  logic                        rsp_ready_i [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [P_AXI_DATA_W-1:0]     rsp_rdata_o [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering
    output logic [1:0]                  rsp_resp_o  [0:N_TILE-1],  // verilog_lint: waive unpacked-dimensions-range-ordering

    // Edge AXI4 master toward hbm4_ctrl Port-1 (`lpu_*`)
    output logic [P_AXI_ID_W-1:0]       awid_o,
    output logic [P_AXI_ADDR_W-1:0]     awaddr_o,
    output logic [7:0]                  awlen_o,
    output logic [2:0]                  awsize_o,
    output logic [1:0]                  awburst_o,
    output logic [3:0]                  awqos_o,
    output logic                        awvalid_o,
    input  logic                        awready_i,

    output logic [P_AXI_DATA_W-1:0]     wdata_o,
    output logic [P_AXI_DATA_W/8-1:0]   wstrb_o,
    output logic                        wlast_o,
    output logic                        wvalid_o,
    input  logic                        wready_i,

    input  logic [P_AXI_ID_W-1:0]       bid_i,
    input  logic [1:0]                  bresp_i,
    input  logic                        bvalid_i,
    output logic                        bready_o,

    output logic [P_AXI_ID_W-1:0]       arid_o,
    output logic [P_AXI_ADDR_W-1:0]     araddr_o,
    output logic [7:0]                  arlen_o,
    output logic [2:0]                  arsize_o,
    output logic [1:0]                  arburst_o,
    output logic [3:0]                  arqos_o,
    output logic                        arvalid_o,
    input  logic                        arready_i,

    input  logic [P_AXI_ID_W-1:0]       rid_i,
    input  logic [P_AXI_DATA_W-1:0]     rdata_i,
    input  logic [1:0]                  rresp_i,
    input  logic                        rlast_i,
    input  logic                        rvalid_i,
    output logic                        rready_o
);

  // Per-tile AXI master wires
  logic [P_AXI_ID_W-1:0]     t_awid    [0:N_TILE-1];
  logic [P_AXI_ADDR_W-1:0]   t_awaddr  [0:N_TILE-1];
  logic [7:0]                t_awlen   [0:N_TILE-1];
  logic [2:0]                t_awsize  [0:N_TILE-1];
  logic [1:0]                t_awburst [0:N_TILE-1];
  logic [3:0]                t_awqos   [0:N_TILE-1];
  logic                      t_awvalid [0:N_TILE-1];
  logic                      t_awready [0:N_TILE-1];

  logic [P_AXI_DATA_W-1:0]   t_wdata   [0:N_TILE-1];
  logic [P_AXI_DATA_W/8-1:0] t_wstrb   [0:N_TILE-1];
  logic                      t_wlast   [0:N_TILE-1];
  logic                      t_wvalid  [0:N_TILE-1];
  logic                      t_wready  [0:N_TILE-1];

  logic [P_AXI_ID_W-1:0]     t_bid     [0:N_TILE-1];
  logic [1:0]                t_bresp   [0:N_TILE-1];
  logic                      t_bvalid  [0:N_TILE-1];
  logic                      t_bready  [0:N_TILE-1];

  logic [P_AXI_ID_W-1:0]     t_arid    [0:N_TILE-1];
  logic [P_AXI_ADDR_W-1:0]   t_araddr  [0:N_TILE-1];
  logic [7:0]                t_arlen   [0:N_TILE-1];
  logic [2:0]                t_arsize  [0:N_TILE-1];
  logic [1:0]                t_arburst [0:N_TILE-1];
  logic [3:0]                t_arqos   [0:N_TILE-1];
  logic                      t_arvalid [0:N_TILE-1];
  logic                      t_arready [0:N_TILE-1];

  logic [P_AXI_ID_W-1:0]     t_rid     [0:N_TILE-1];
  logic [P_AXI_DATA_W-1:0]   t_rdata   [0:N_TILE-1];
  logic [1:0]                t_rresp   [0:N_TILE-1];
  logic                      t_rlast   [0:N_TILE-1];
  logic                      t_rvalid  [0:N_TILE-1];
  logic                      t_rready  [0:N_TILE-1];

  for (genvar gi = 0; gi < int'(N_TILE); gi++) begin : g_tile
    lpu_stub_master #(
        .P_AXI_ID_W   (P_AXI_ID_W),
        .P_AXI_ADDR_W (P_AXI_ADDR_W),
        .P_AXI_DATA_W (P_AXI_DATA_W)
    ) u_stub (
        .clk_i       (clk_i),
        .rst_ni      (rst_ni),
        .cmd_valid_i (cmd_valid_i[gi]),
        .cmd_ready_o (cmd_ready_o[gi]),
        .cmd_we_i    (cmd_we_i[gi]),
        .cmd_id_i    (cmd_id_i[gi]),
        .cmd_addr_i  (cmd_addr_i[gi]),
        .cmd_wdata_i (cmd_wdata_i[gi]),
        .cmd_wstrb_i (cmd_wstrb_i[gi]),
        .cmd_qos_i   (cmd_qos_i[gi]),
        .rsp_valid_o (rsp_valid_o[gi]),
        .rsp_ready_i (rsp_ready_i[gi]),
        .rsp_rdata_o (rsp_rdata_o[gi]),
        .rsp_resp_o  (rsp_resp_o[gi]),
        .awid_o      (t_awid[gi]),
        .awaddr_o    (t_awaddr[gi]),
        .awlen_o     (t_awlen[gi]),
        .awsize_o    (t_awsize[gi]),
        .awburst_o   (t_awburst[gi]),
        .awqos_o     (t_awqos[gi]),
        .awvalid_o   (t_awvalid[gi]),
        .awready_i   (t_awready[gi]),
        .wdata_o     (t_wdata[gi]),
        .wstrb_o     (t_wstrb[gi]),
        .wlast_o     (t_wlast[gi]),
        .wvalid_o    (t_wvalid[gi]),
        .wready_i    (t_wready[gi]),
        .bid_i       (t_bid[gi]),
        .bresp_i     (t_bresp[gi]),
        .bvalid_i    (t_bvalid[gi]),
        .bready_o    (t_bready[gi]),
        .arid_o      (t_arid[gi]),
        .araddr_o    (t_araddr[gi]),
        .arlen_o     (t_arlen[gi]),
        .arsize_o    (t_arsize[gi]),
        .arburst_o   (t_arburst[gi]),
        .arqos_o     (t_arqos[gi]),
        .arvalid_o   (t_arvalid[gi]),
        .arready_i   (t_arready[gi]),
        .rid_i       (t_rid[gi]),
        .rdata_i     (t_rdata[gi]),
        .rresp_i     (t_rresp[gi]),
        .rlast_i     (t_rlast[gi]),
        .rvalid_i    (t_rvalid[gi]),
        .rready_o    (t_rready[gi])
    );

    // F8: non-edge tiles stall on AXI -- never stomp / overwrite edge traffic.
    if (gi == int'(EDGE_TILE)) begin : g_edge
      assign t_awready[gi] = awready_i;
      assign t_wready[gi]  = wready_i;
      assign t_bid[gi]     = bid_i;
      assign t_bresp[gi]   = bresp_i;
      assign t_bvalid[gi]  = bvalid_i;
      assign t_arready[gi] = arready_i;
      assign t_rid[gi]     = rid_i;
      assign t_rdata[gi]   = rdata_i;
      assign t_rresp[gi]   = rresp_i;
      assign t_rlast[gi]   = rlast_i;
      assign t_rvalid[gi]  = rvalid_i;
    end else begin : g_stall
      assign t_awready[gi] = 1'b0;
      assign t_wready[gi]  = 1'b0;
      assign t_bid[gi]     = '0;
      assign t_bresp[gi]   = 2'b00;
      assign t_bvalid[gi]  = 1'b0;
      assign t_arready[gi] = 1'b0;
      assign t_rid[gi]     = '0;
      assign t_rdata[gi]   = '0;
      assign t_rresp[gi]   = 2'b00;
      assign t_rlast[gi]   = 1'b0;
      assign t_rvalid[gi]  = 1'b0;
    end
  end

  // Edge mux: fixed EDGE_TILE toward Port-1 (reset-idle when that tile idle).
  assign awid_o    = t_awid[EDGE_TILE];
  assign awaddr_o  = t_awaddr[EDGE_TILE];
  assign awlen_o   = t_awlen[EDGE_TILE];
  assign awsize_o  = t_awsize[EDGE_TILE];
  assign awburst_o = t_awburst[EDGE_TILE];
  assign awqos_o   = t_awqos[EDGE_TILE];
  assign awvalid_o = t_awvalid[EDGE_TILE];

  assign wdata_o  = t_wdata[EDGE_TILE];
  assign wstrb_o  = t_wstrb[EDGE_TILE];
  assign wlast_o  = t_wlast[EDGE_TILE];
  assign wvalid_o = t_wvalid[EDGE_TILE];

  assign bready_o = t_bready[EDGE_TILE];

  assign arid_o    = t_arid[EDGE_TILE];
  assign araddr_o  = t_araddr[EDGE_TILE];
  assign arlen_o   = t_arlen[EDGE_TILE];
  assign arsize_o  = t_arsize[EDGE_TILE];
  assign arburst_o = t_arburst[EDGE_TILE];
  assign arqos_o   = t_arqos[EDGE_TILE];
  assign arvalid_o = t_arvalid[EDGE_TILE];

  assign rready_o = t_rready[EDGE_TILE];

endmodule : lpu_mesh_top
