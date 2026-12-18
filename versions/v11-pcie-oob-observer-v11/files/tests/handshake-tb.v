`timescale 1ns/1ps
module BUFG(input I,output O);assign O=I;endmodule
module BSCANE2 #(parameter JTAG_CHAIN=2)(output reg CAPTURE=0,SHIFT=0,TCK=0,SEL=1,TDI=0,input TDO);endmodule
module tb;
reg sys=0,tx=0;always #10 sys=~sys;always #5 tx=~tx;
reg[15:0] flags=16'h105;reg[5:0]state=4;
wire jtag_clk;assign jtag_clk=dut.tap.TCK;mcpu_oob_probe dut(sys,tx,jtag_clk,flags[1:0]);
reg[191:0]expected,received;integer i;
task edge_tck;begin #2;dut.tap.TCK=1;#2;dut.tap.TCK=0;end endtask
task capture;begin dut.tap.CAPTURE=1;edge_tck;dut.tap.CAPTURE=0;end endtask
task idle8;begin repeat(8)edge_tck;end endtask
task check(input ok,input[255:0]msg);begin if(!ok)begin $display("FAIL %s",msg);$fatal;end end endtask
initial begin
 #2000000;idle8;capture;
 #300;idle8;expected=dut.snapshot;capture;
 check(dut.serial==expected,"coherent ready capture");check(expected[191:80]!=0,"upper half contains measured data");check(dut.serial[31:0]==32'h4d43504f,"distinct magic");
 // A second request while the first is unacknowledged must return zero, not torn state.
 capture;check(dut.serial==0,"busy capture yields zero");
 #300;idle8;expected=dut.snapshot;capture;check(dut.serial==expected,"busy recovery");
 dut.tap.SHIFT=1;
 for(i=0;i<192;i=i+1)begin received[i]=dut.tap.TDO;edge_tck;end
 dut.tap.SHIFT=0;check(received==expected,"192-bit LSB-first serial integrity");
 check(dut.serial==0,"zero fill after full shift");
 dut.tap.SEL=0;expected=dut.serial;capture;check(dut.serial==expected,"unselected capture ignored");
 $display("PASS snapshot handshake: coherent capture, busy rejection/recovery, 192-bit serial order, unselected ignore");$finish;
end
endmodule
