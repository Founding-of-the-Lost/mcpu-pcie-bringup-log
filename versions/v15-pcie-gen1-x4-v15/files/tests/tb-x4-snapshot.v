`timescale 1ns/1ps
module tb;
 reg sys=0;always #5 sys=~sys;reg tck=0,sel=1,cap=0,shift=0;
 reg[255:0]p=256'h123456789abcdef0f00d0123456789ab13579bdf2468ace055aa55aa0f0ff0f0;wire tdo;
 mcpu_x4_snapshot dut(sys,tck,p,sel,cap,shift,tdo);
 task tick;begin #3;tck=1;#3;tck=0;#3;end endtask
 task capture;begin shift=0;cap=1;tick;cap=0;end endtask
 reg[255:0]got;integer i;
 initial begin
  capture;#100;repeat(4)tick;capture;
  shift=1;for(i=0;i<256;i=i+1)begin got[i]=tdo;tick;end shift=0;
  if(got!==p)$fatal(1,"256bit snapshot");
  $display("X4_SNAPSHOT_TEST_PASS");$finish;
 end
endmodule
