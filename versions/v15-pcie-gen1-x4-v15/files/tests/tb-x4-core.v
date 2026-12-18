`timescale 1ns/1ps
module tb;
 reg sys=0,pipe=0,run=1;always #10 sys=~sys;always #4 if(run)pipe=~pipe;else pipe=0;
 reg[31:0]flags=32'h10101010;reg[7:0]pd=0;wire[255:0]payload;
 mcpu_x4_core #(.TICK_CYCLES(5))dut(sys,pipe,flags,pd,24'h400000,payload);
 initial begin
  repeat(5)@(negedge pipe);
  // A single8ns RX-valid pulse on lane2 and RX-active pulse on lane3.
  flags[19]=1;flags[28]=0;@(negedge pipe);flags=32'h10101010;
  // A status011 PHY pulse in P0 must not qualify receiver detection.
  flags[7:0]=8'b01110101;@(negedge pipe);flags=32'h10101010;
  // Same coherent pins in P1 qualify a present receiver on lane1.
  pd[3:2]=2'b10;flags[15:8]=8'b01110101;@(negedge pipe);flags=32'h10101010;pd=0;
  run=0;repeat(10)@(negedge sys);
  if(payload[31:0]!==32'h4d435034||payload[39:32]!==15||payload[47:40]!==8'h14)$fatal(1,"identity");
  if(payload[155]!==1||payload[196]!==1||payload[139]!==0||payload[180]!==0)$fatal(1,"sticky lanes after PIPE stop");
  if(payload[211:208]!==4'b0010||payload[215:212]!==4'b0010)$fatal(1,"P1 qualification");
  if(payload[231:224]!==8'hdb)$fatal(1,"coherent detector context");
  $display("X4_PACKET=%h",payload);$display("X4_NATIVE_EVENT_TEST_PASS");$finish;
 end
endmodule
