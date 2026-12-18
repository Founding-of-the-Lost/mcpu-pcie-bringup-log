`timescale 1ns/1ps
module tb;
 reg clk=0;always #5 clk=~clk;
 reg valid=0;wire ready;reg[7:0]op=0,flags=0;reg[127:0]args=0;
 wire done;wire[7:0]status;wire[1263:0]snapshot;
 pcie_diagnostic_engine dut(clk,valid,ready,op,flags,args,done,status,snapshot);
 integer i,count=0;reg[1263:0]held=0;
 initial begin
  repeat(2) @(negedge clk);
  for(i=0;i<300;i=i+1) begin
   valid=(i%3!=0);op=(i%7==0)?8'hff:8'he0;flags=i;args={$random,$random,$random,$random};
   @(posedge clk);#1;
   if(ready!==1 || done!==valid)$fatal(1,"handshake mismatch at %0d",i);
   if(valid) begin
    count=count+1;
    if(snapshot[31:0]!==32'h31444350 || snapshot[39:32]!==1 || snapshot[47:40]!==op || snapshot[55:48]!==flags || snapshot[183:56]!==args || snapshot[215:184]!==count || snapshot[1263:216]!==0)$fatal(1,"echo/snapshot mismatch at %0d",i);
    if(status!==((op==8'he0)?8'h00:8'h01))$fatal(1,"opcode status mismatch");
    held=snapshot;
   end else if(snapshot!==held)$fatal(1,"idle changed retained response");
   @(negedge clk);
  end
  $display("DIAGNOSTIC_ENGINE_PASS accepted=%0d cycles=300",count);$finish;
 end
endmodule
