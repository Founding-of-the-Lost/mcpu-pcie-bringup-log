module mcpu_pcie_status_probe(input sys_clk,input ref_clk,input perst_n,input mmcm_locked,input cpll_locked,input user_link,input rx_idle,input user_reset,input [5:0] ltssm);
wire capture,shift,tck,sel,tdi,tck_clk;wire tdo;
(* keep = "true" *) BSCANE2 #(.JTAG_CHAIN(2)) tap(.CAPTURE(capture),.SHIFT(shift),.TCK(tck),.SEL(sel),.TDI(tdi),.TDO(tdo));
BUFG tck_buf(.I(tck),.O(tck_clk));
reg [23:0] sys_count=0,ref_count=0;always @(posedge sys_clk)sys_count<=sys_count+1'b1;always @(posedge ref_clk)ref_count<=ref_count+1'b1;
wire [23:0] ref_gray=(ref_count>>1)^ref_count;
(* ASYNC_REG="TRUE" *) reg [7:0] ref_sync0=0,ref_sync1=0;
(* ASYNC_REG="TRUE" *) reg [11:0] status_sync0=0,status_sync1=0;
reg request=0,ack=0;
(* ASYNC_REG="TRUE" *) reg req0=0,req1=0,ack0=0,ack1=0;
reg [63:0] snapshot=0,serial=0;
always @(posedge sys_clk)begin
 ref_sync0<=ref_gray[23:16];ref_sync1<=ref_sync0;
 status_sync0<={ltssm,user_reset,rx_idle,user_link,cpll_locked,mmcm_locked,perst_n};status_sync1<=status_sync0;
 req0<=request;req1<=req0;
 if(req1!=ack)begin snapshot<={ref_sync1,sys_count[23:16],4'h1,status_sync1,32'h4d435053};ack<=req1;end
end
always @(posedge tck_clk)begin
 ack0<=ack;ack1<=ack0;
 if(sel && capture)begin
  if(ack1==request)begin serial<=snapshot;request<=~request;end else serial<=0;
 end else if(sel && shift)serial<={1'b0,serial[63:1]};
end
assign tdo=serial[0];
endmodule
