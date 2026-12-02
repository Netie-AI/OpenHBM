// Copyright 2026 The Netie Open HBM Authors
// SPDX-License-Identifier: Apache-2.0
//
// Formal bijection wrapper: two addr_map_xor instances share region/mode.
`default_nettype none
`timescale 1ns/1ps

module addr_map_inj_wrapper;
  import addr_map_pkg::*;

  logic [SaW-1:0] sa1_i;
  logic [SaW-1:0] sa2_i;
  region_t         region_i;
  mode_e           default_mode_i;
  pa_t             pa1_o;
  pa_t             pa2_o;

  addr_map_xor u_map0 (
      .sa_i(sa1_i),
      .region_i(region_i),
      .default_mode_i(default_mode_i),
      .pa_o(pa1_o)
  );

  addr_map_xor u_map1 (
      .sa_i(sa2_i),
      .region_i(region_i),
      .default_mode_i(default_mode_i),
      .pa_o(pa2_o)
  );

`ifndef SYNTHESIS
  always_comb begin
    if (sa1_i != sa2_i) begin
      assert (pa1_o != pa2_o);
    end
  end
`endif

endmodule : addr_map_inj_wrapper
