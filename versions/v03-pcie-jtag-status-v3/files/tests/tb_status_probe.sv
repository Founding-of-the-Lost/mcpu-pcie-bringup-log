`timescale 1ns/1ps
module BSCANE2 #(parameter JTAG_CHAIN=2)(output reg CAPTURE=0,output reg SHIFT=0,output reg TCK=0,output reg SEL=1,output reg TDI=0,input TDO);always #50 TCK=~TCK;endmodule
module BUFG(input I,output O);assign O=I;endmodule
module tb;
reg clk=0,refclk=0,ref_on=1;always #10 clk=~clk;always #5 if(ref_on)refclk=~refclk;else refclk=0;
reg perst=1,mmcm=1,cpll=1,linkup=1,idle=0,rst=0;reg [5:0] state=6'h2a;
mcpu_pcie_status_probe dut(clk,refclk,perst,mmcm,cpll,linkup,idle,rst,state);
reg [63:0] data;reg[7:0] a,b;
task fetch;integer i;begin
 @(negedge dut.tap.TCK);dut.tap.CAPTURE=1;dut.tap.SHIFT=0;
 @(negedge dut.tap.TCK);dut.tap.CAPTURE=0;dut.tap.SHIFT=1;
 for(i=0;i<64;i=i+1)begin @(posedge dut.tap.TCK);data[i]=dut.tap.TDO;@(negedge dut.tap.TCK);end
 dut.tap.SHIFT=0;
end endtask
initial begin
 #1000;fetch;fetch;fetch;
 if(data[31:0]!==32'h4d435053||data[47:44]!==4'h1)$fatal(1,"frame identity");
 if(data[43:32]!=={6'h2a,6'b001111})$fatal(1,"status bit order %h",data);
 a=data[63:56];#1000000;fetch;fetch;b=data[63:56];if(a==b)$fatal(1,"reference progress missing");
 ref_on=0;#100000;fetch;fetch;a=data[63:56];#1000000;fetch;fetch;if(a!==data[63:56])$fatal(1,"stopped reference changed");
 perst=0;mmcm=0;cpll=0;linkup=0;idle=1;rst=1;state=6'h15;#1000;fetch;fetch;
 if(data[43:32]!=={6'h15,6'b110000})$fatal(1,"updated status snapshot");
 a=data[55:48];#2000000;fetch;fetch;if(a==data[55:48])$fatal(1,"system heartbeat stalled");
 $display("JTAG_STATUS_PROTOCOL_PASS capture_shift_handshake flag_mapping reference_stop system_progress");$finish;
end
initial begin #10000000;$fatal(1,"timeout");end
endmodule
