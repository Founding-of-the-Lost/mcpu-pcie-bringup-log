`timescale 1ns/1ps
module BSCANE2 #(parameter JTAG_CHAIN=2)(output reg CAPTURE=0,output reg SHIFT=0,output reg TCK=0,output reg SEL=1,output reg TDI=0,input TDO);always #50 TCK=~TCK;endmodule
module BUFG(input I,output O);assign O=I;endmodule
module tb;
reg sys=0;always #10 sys=~sys;
reg [3:0] refs=0;reg [3:0] enabled=4'b1011;
always #5 if(enabled[0])refs[0]=~refs[0];else refs[0]=0;
always #4 if(enabled[1])refs[1]=~refs[1];else refs[1]=0;
always #3 if(enabled[2])refs[2]=~refs[2];else refs[2]=0;
always #7 if(enabled[3])refs[3]=~refs[3];else refs[3]=0;
mcpu_refclock_scan_logic dut(sys,refs);reg [95:0] data;reg[95:0] prior;integer j;
task fetch;integer i;begin
 @(negedge dut.tap.TCK);dut.tap.CAPTURE=1;dut.tap.SHIFT=0;
 @(negedge dut.tap.TCK);dut.tap.CAPTURE=0;dut.tap.SHIFT=1;
 for(i=0;i<96;i=i+1)begin @(posedge dut.tap.TCK);data[i]=dut.tap.TDO;@(negedge dut.tap.TCK);end
 dut.tap.SHIFT=0;
end endtask
initial begin
 #1000;fetch;fetch;fetch;
 if(data[31:0]!==32'h4d435243 || data[79:72]!==8'h1 || data[95:80]!==0)$fatal(1,"identity/version/padding");
 prior=data;#2000000;fetch;fetch;
 for(j=0;j<4;j=j+1)begin
 if(enabled[j] && data[32+j*8+:8]===prior[32+j*8+:8])$fatal(1,"active clock not progressing %d",j);
 if(!enabled[j] && data[32+j*8+:8]!==0)$fatal(1,"inactive input nonzero");
 end
 enabled=0;#100000;fetch;fetch;prior=data;#2000000;fetch;fetch;
 if(data[63:32]!==prior[63:32])$fatal(1,"stopped clocks progressing");
 if(data[71:64]===prior[71:64])$fatal(1,"system stalled");
 $display("REFCLOCK_SCAN_PROTOCOL_PASS identity version padding all_four_fields active_and_stopped_clocks heartbeat");$finish;
end
initial begin #10000000;$fatal(1,"timeout");end
endmodule
