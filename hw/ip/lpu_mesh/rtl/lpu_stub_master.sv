// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// lpu_stub_master -- YAGNI AXI4 master stub for H10 mesh MVP / Port-1 attach.
// Drives the reduced-full AXI subset toward hbm4_ctrl Port-1 (`lpu_*` slave):
//   INCR single-beat (len=0); WRAP/FIXED left to slave DECERR if miswired.
// Not RedMulE. Not N>=2 mesh (H10-03). No overwrite-queues.
//
// Cycle narrative (rising-edge, one outstanding cmd):
//   IDLE: AXI channel valids low; accept soft cmd when cmd_valid_i && cmd_ready_o.
//   WR:   AW+W both asserted (INCR, awlen=0, wlast=1) until both handshakes done.
//   B:    Wait for BVALID/BREADY; then return soft rsp (resp from bresp).
//   RD:   AR asserted (INCR, arlen=0) until handshake; then wait R (rlast).
//   RSP:  Present soft rsp until rsp_ready_i; return IDLE.
// Soft cmd/rsp is for TB or future mesh fabric -- not TileLink-C.
`default_nettype none
`timescale 1ns/1ps

module lpu_stub_master #(
    parameter int unsigned P_AXI_ID_W   = hbm4_ctrl_pkg::AXI_ID_W,
    parameter int unsigned P_AXI_ADDR_W = hbm4_ctrl_pkg::AXI_ADDR_W,
    parameter int unsigned P_AXI_DATA_W = hbm4_ctrl_pkg::AXI_DATA_W
) (
    input  logic                        clk_i,
    input  logic                        rst_ni,

    // Soft command (one outstanding)
    input  logic                        cmd_valid_i,
    output logic                        cmd_ready_o,
    input  logic                        cmd_we_i,
    input  logic [P_AXI_ID_W-1:0]       cmd_id_i,
    input  logic [P_AXI_ADDR_W-1:0]     cmd_addr_i,
    input  logic [P_AXI_DATA_W-1:0]     cmd_wdata_i,
    input  logic [P_AXI_DATA_W/8-1:0]   cmd_wstrb_i,
    input  logic [3:0]                  cmd_qos_i,

    output logic                        rsp_valid_o,
    input  logic                        rsp_ready_i,
    output logic [P_AXI_DATA_W-1:0]     rsp_rdata_o,
    output logic [1:0]                  rsp_resp_o,

    // AXI4 master toward controller Port-1 (wire to lpu_* on hbm4_ctrl)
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

  // Match hbm4_ctrl_axi4_pkg::BURST_INCR without importing (yosys/FPV friendly).
  localparam logic [1:0] BurstIncr = 2'b01;
  // size = log2(bytes) for full data width (64b -> 8B -> 3)
  localparam logic [2:0] AxSize = 3'( $clog2(P_AXI_DATA_W / 8) );

  typedef enum logic [2:0] {
    ST_IDLE = 3'd0,
    ST_WR   = 3'd1,
    ST_B    = 3'd2,
    ST_RD   = 3'd3,
    ST_R    = 3'd4,
    ST_RSP  = 3'd5
  } state_e;

  state_e state_q, state_d;

  logic [P_AXI_ID_W-1:0]     id_q;
  logic [P_AXI_ADDR_W-1:0]   addr_q;
  logic [P_AXI_DATA_W-1:0]   wdata_q;
  logic [P_AXI_DATA_W/8-1:0] wstrb_q;
  logic [3:0]                qos_q;
  logic                      aw_done_q, w_done_q;
  logic [P_AXI_DATA_W-1:0]   rdata_q;
  logic [1:0]                resp_q;

  logic aw_fire, w_fire, ar_fire, b_fire, r_fire;

  assign aw_fire = awvalid_o && awready_i;
  assign w_fire  = wvalid_o && wready_i;
  assign ar_fire = arvalid_o && arready_i;
  assign b_fire  = bvalid_i && bready_o;
  assign r_fire  = rvalid_i && rready_o && rlast_i;

  assign cmd_ready_o = (state_q == ST_IDLE);

  always_comb begin : g_next
    state_d = state_q;
    unique case (state_q)
      ST_IDLE: begin
        if (cmd_valid_i && cmd_ready_o) begin
          state_d = cmd_we_i ? ST_WR : ST_RD;
        end
      end
      ST_WR: begin
        if ((aw_done_q || aw_fire) && (w_done_q || w_fire)) begin
          state_d = ST_B;
        end
      end
      ST_B: begin
        if (b_fire) begin
          state_d = ST_RSP;
        end
      end
      ST_RD: begin
        if (ar_fire) begin
          state_d = ST_R;
        end
      end
      ST_R: begin
        if (r_fire) begin
          state_d = ST_RSP;
        end
      end
      ST_RSP: begin
        if (rsp_valid_o && rsp_ready_i) begin
          state_d = ST_IDLE;
        end
      end
      default: state_d = ST_IDLE;
    endcase
  end

  always_ff @(posedge clk_i or negedge rst_ni) begin : g_seq
    if (!rst_ni) begin
      state_q   <= ST_IDLE;
      id_q      <= '0;
      addr_q    <= '0;
      wdata_q   <= '0;
      wstrb_q   <= '0;
      qos_q     <= '0;
      aw_done_q <= 1'b0;
      w_done_q  <= 1'b0;
      rdata_q   <= '0;
      resp_q    <= 2'b00;
    end else begin
      state_q <= state_d;

      if (state_q == ST_IDLE && cmd_valid_i && cmd_ready_o) begin
        id_q    <= cmd_id_i;
        addr_q  <= cmd_addr_i;
        wdata_q <= cmd_wdata_i;
        wstrb_q <= cmd_wstrb_i;
        qos_q   <= cmd_qos_i;
        aw_done_q <= 1'b0;
        w_done_q  <= 1'b0;
      end

      if (state_q == ST_WR) begin
        if (aw_fire) begin
          aw_done_q <= 1'b1;
        end
        if (w_fire) begin
          w_done_q <= 1'b1;
        end
      end

      if (b_fire) begin
        resp_q  <= bresp_i;
        rdata_q <= '0;
      end
      if (r_fire) begin
        // rid_i mirrored by slave; stub does not check ID match (YAGNI).
        resp_q  <= rresp_i;
        rdata_q <= rdata_i;
      end
    end
  end

  always_comb begin : g_axi_out
    awid_o    = id_q;
    awaddr_o  = addr_q;
    awlen_o   = 8'd0;
    awsize_o  = AxSize;
    awburst_o = BurstIncr;
    awqos_o   = qos_q;
    awvalid_o = (state_q == ST_WR) && !aw_done_q;

    wdata_o  = wdata_q;
    wstrb_o  = wstrb_q;
    wlast_o  = 1'b1;
    wvalid_o = (state_q == ST_WR) && !w_done_q;

    bready_o = (state_q == ST_B);

    arid_o    = id_q;
    araddr_o  = addr_q;
    arlen_o   = 8'd0;
    arsize_o  = AxSize;
    arburst_o = BurstIncr;
    arqos_o   = qos_q;
    arvalid_o = (state_q == ST_RD);

    rready_o = (state_q == ST_R);

    rsp_valid_o = (state_q == ST_RSP);
    rsp_rdata_o = rdata_q;
    rsp_resp_o  = resp_q;
  end

endmodule : lpu_stub_master
