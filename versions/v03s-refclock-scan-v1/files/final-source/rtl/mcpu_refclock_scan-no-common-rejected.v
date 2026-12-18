module mcpu_refclock_scan(input clk50,input [3:0] ref_p,input [3:0] ref_n);
wire sys_clk;BUFG sys_buf(.I(clk50),.O(sys_clk));
wire [3:0] ref_raw,ref_clk;
genvar i;
generate for(i=0;i<4;i=i+1)begin: clocks
 IBUFDS_GTE2 ib(.I(ref_p[i]),.IB(ref_n[i]),.CEB(1'b0),.O(ref_raw[i]));
 BUFG bg(.I(ref_raw[i]),.O(ref_clk[i]));
end endgenerate
mcpu_refclock_scan_logic logic_core(.sys_clk(sys_clk),.ref_clk(ref_clk));
endmodule
module mcpu_refclock_scan_logic(input sys_clk,input [3:0] ref_clk);
wire capture,shift,tck,sel,tdi,tdo,tck_clk;
BSCANE2 #(.JTAG_CHAIN(2)) tap(.CAPTURE(capture),.SHIFT(shift),.TCK(tck),.SEL(sel),.TDI(tdi),.TDO(tdo));
BUFG tck_buf(.I(tck),.O(tck_clk));
reg [23:0] sys_count=0;always @(posedge sys_clk)sys_count<=sys_count+1'b1;
wire [31:0] sampled;
genvar j;
generate for(j=0;j<4;j=j+1)begin: monitor
 reg [23:0] count=0;always @(posedge ref_clk[j])count<=count+1'b1;
 wire [23:0] gray=count^(count>>1);
 (* ASYNC_REG="TRUE" *) reg [7:0] sync0=0,sync1=0;
 always @(posedge sys_clk)begin sync0<=gray[23:16];sync1<=sync0;end
 assign sampled[j*8+:8]=sync1;
end endgenerate
reg request=0,ack=0;
(* ASYNC_REG="TRUE" *) reg req0=0,req1=0,ack0=0,ack1=0;
reg [95:0] snapshot=0,serial=0;
always @(posedge sys_clk)begin
 req0<=request;req1<=req0;
 if(req1!=ack)begin snapshot<={16'h0,8'h1,sys_count[23:16],sampled,32'h4d435243};ack<=req1;end
end
always @(posedge tck_clk)begin
 ack0<=ack;ack1<=ack0;
 if(sel && capture)begin if(ack1==request)begin serial<=snapshot;request<=~request;end else serial<=0;end
 else if(sel && shift)serial<={1'b0,serial[95:1]};
end
assign tdo=serial[0];
endmodule
