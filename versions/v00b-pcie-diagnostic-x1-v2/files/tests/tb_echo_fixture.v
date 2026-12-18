`timescale 1ns/1ps
module tb;
reg clk=0;always #5 clk=~clk;
reg valid=0;wire ready;reg[7:0]op=8'he0,flags=8'ha5;reg[127:0]args=128'h0f0e0d0c0b0a09080706050403020100;wire done;wire[7:0]status;wire[1263:0]snapshot;
pcie_diagnostic_engine dut(clk,valid,ready,op,flags,args,done,status,snapshot);
initial begin
 @(negedge clk);valid=1;@(posedge clk);#1;
 if(!ready||!done||status!==0)$fatal(1,"diagnostic fixture handshake failed");
 $display("FIXTURE_SNAPSHOT=%h",snapshot);$display("FIXTURE_REQUEST=%h",args);$finish;
end
endmodule
