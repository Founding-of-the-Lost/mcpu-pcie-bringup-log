reg clk=0;always #10 clk=~clk;reg reset=0;
 reg [11:0] awaddr=0,araddr=0;reg awvalid=0,wvalid=0,arvalid=0,bready=0,rready=0;
 reg [31:0] wdata=0;reg [3:0] wstrb=0;
 wire awready,wready,bvalid,arready,rvalid,attention;wire [1:0] bresp,rresp;wire [31:0] rdata;
 wire cmd_valid,cmd_ready,engine_done;wire [7:0] cmd_op,cmd_flags,engine_status;wire [127:0] cmd_args;wire [1263:0] engine_snapshot;
 mcpu_axil_mailbox box(clk,reset,awaddr,awvalid,awready,wdata,wstrb,wvalid,wready,bresp,bvalid,bready,araddr,arvalid,arready,rdata,rresp,rvalid,rready,cmd_valid,cmd_ready,cmd_op,cmd_flags,cmd_args,engine_done,engine_status,engine_snapshot,attention);
 `include "bfm.svh"
