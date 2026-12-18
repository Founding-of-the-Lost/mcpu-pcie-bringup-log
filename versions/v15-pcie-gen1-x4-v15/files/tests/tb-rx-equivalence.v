`timescale 1ns/1ps
module tb;
reg sys=0,pipe=0,refclk=0,run=1;always #10 sys=~sys;always #10 refclk=~refclk;always #4 if(run)pipe=~pipe;else pipe=0;
reg[7:0]flags=8'h10;reg[1:0]lost=0;wire[511:0]a,b;
gold_core #(.TICK_CYCLES(5))gold(sys,pipe,refclk,flags,lost,8'd1,a);
mcpu_rx_diagnostic_core #(.TICK_CYCLES(5))dut(sys,pipe,refclk,flags,lost,8'd1,b);
always @(negedge sys)begin #1;if(a!==b)$fatal(1,"Full512bit observer payload differs");end
task boundary(input[31:0]state);begin
 @(negedge pipe);gold.pipe_cycles=state;dut.pipe_cycles=state;gold.pipe_gray=(state>>1)^state;dut.pipe_gray=(state>>1)^state;
 dut.carry8=&state[7:0];dut.carry16=&state[15:0];dut.carry24=&state[23:0];repeat(20)@(negedge pipe);
end endtask
integer i;
initial begin
 repeat(20)@(negedge pipe);boundary(32'h000000fc);boundary(32'h0000fffc);boundary(32'h00fffffc);boundary(32'hfffffffc);
 for(i=0;i<300;i=i+1)begin @(negedge pipe);flags=$random;lost=$random;end
 @(negedge pipe);run=0;repeat(20)@(negedge sys);$display("FULL_RX_PAYLOAD_EQUIVALENCE_PASS");$finish;
end
endmodule
