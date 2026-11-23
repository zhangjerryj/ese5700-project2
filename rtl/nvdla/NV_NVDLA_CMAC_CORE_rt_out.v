// ================================================================
// NVDLA Open Source Project
//
// Copyright(c) 2016 - 2017 NVIDIA Corporation. Licensed under the
// NVDLA Open Hardware License; Check "LICENSE" which comes with
// this distribution for more information.
// ================================================================
// File Name: NV_NVDLA_CMAC_CORE_rt_out.v
// ================================================================
// NVDLA Open Source Project
// 
// Copyright(c) 2016 - 2017 NVIDIA Corporation.  Licensed under the
// NVDLA Open Hardware License; Check "LICENSE" which comes with 
// this distribution for more information.
// ================================================================
// File Name: NV_NVDLA_CMAC.h
`define DESIGNWARE_NOEXIST 1
module NV_NVDLA_CMAC_CORE_rt_out (
   nvdla_core_clk
  ,nvdla_wg_clk
  ,nvdla_core_rstn
  ,cfg_is_wg
  ,cfg_reg_en

,out_data0 
,out_data1 
,out_data2 
,out_data3 
  ,out_mask
  ,out_pd
  ,out_pvld
  ,dp2reg_done

,mac2accu_data0 
,mac2accu_data1 
,mac2accu_data2 
,mac2accu_data3 
  ,mac2accu_mask
  ,mac2accu_pd
  ,mac2accu_pvld
  );
input nvdla_core_clk;
input nvdla_wg_clk;
input nvdla_core_rstn;
input cfg_is_wg;
input cfg_reg_en;

input[19 -1:0] out_data0; 
input[19 -1:0] out_data1; 
input[19 -1:0] out_data2; 
input[19 -1:0] out_data3; 
input [8/2 -1:0] out_mask;
input [8:0] out_pd;
input out_pvld;
output dp2reg_done;

output[19 -1:0] mac2accu_data0; 
output[19 -1:0] mac2accu_data1; 
output[19 -1:0] mac2accu_data2; 
output[19 -1:0] mac2accu_data3; 
output [8/2 -1:0] mac2accu_mask;
output [8:0] mac2accu_pd;
output mac2accu_pvld;
// Part 1(e): bypass both output transport stages.
assign mac2accu_data0 = out_data0;
assign mac2accu_data1 = out_data1;
assign mac2accu_data2 = out_data2;
assign mac2accu_data3 = out_data3;
assign mac2accu_mask = out_mask;
assign mac2accu_pd = out_pd;
assign mac2accu_pvld = out_pvld;
// Remove two transport cycles from done as well; retain its relative timing.
reg done_q;
always @(posedge nvdla_core_clk or negedge nvdla_core_rstn)
  if (!nvdla_core_rstn) done_q <= 1'b0;
  else done_q <= out_pd[8] & out_pd[6] & out_pvld;
assign dp2reg_done = done_q;
endmodule
