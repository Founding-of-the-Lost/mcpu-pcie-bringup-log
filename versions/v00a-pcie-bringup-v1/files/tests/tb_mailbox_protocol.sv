`timescale 1ns/1ps
module tb_mailbox_protocol;
 `include "ports.svh"
 reg allow=1;reg [7:0] latency=0;reg done=0;reg [1263:0] snap=0;integer issued=0;
 assign cmd_ready=allow&&latency==0;assign engine_done=done;assign engine_status=8'h5a;assign engine_snapshot=snap;
 always @(posedge clk)begin
  done<=0;snap<=snap+1;
  if(cmd_valid&&cmd_ready)begin issued<=issued+1;latency<=200;end
  else if(latency!=0)begin latency<=latency-1;if(latency==1)done<=1;end
 end
 reg [31:0] d;reg [1263:0] frozen;integer i,k;
 initial begin
 @(negedge clk);reset=1;repeat(3)@(negedge clk);reset=0;
 read32(0,d,0);if(d!=32'h3150434d)$fatal(1,"identity");read32(4,d,0);if(d!=1)$fatal(1,"ABI");
 // AW and W may arrive together, independently of the skewed BFM cases.
 @(negedge clk);awaddr='h020;awvalid=1;wdata=32'h11223344;wstrb=15;wvalid=1;
 do @(posedge clk);while(!(awready&&wready));@(negedge clk);awvalid=0;wvalid=0;wdata='hx;
 wait(bvalid);if(bresp!=0)$fatal(1,"simultaneous write");@(negedge clk);bready=1;@(negedge clk);bready=0;
 read32('h020,d,0);if(d!=32'h11223344)$fatal(1,"simultaneous data");
 read32('h100,d,2);read32(3,d,2);write32(3,0,15,1,2);write32(0,0,15,-1,2);
 write32('h020,32'h12345678,15,2,0);write32('h020,32'habcdef01,5,-3,0);read32('h020,d,0);if(d!=32'h12cd5601)$fatal(1,"WSTRB");
 allow=0;write32('h034,1,15,0,2);allow=1;
 for(k=0;k<16;k=k+1)begin
  write32('h024,32'ha55a0000+k,15,(k%7)-3,0);write32('h034,k,7,-1,2);
  write32('h034,k,15,(k%5)-2,0);
  write32('h020,32'hdeadbeef,15,0,2);write32('h034,k+1,15,0,2);
  read32('h024,d,0);if(d!=32'ha55a0000+k)$fatal(1,"staging changed while busy");
  wait(attention);@(negedge clk);frozen=box.result[1263:0];
  write32('h038,k+1,15,0,2);write32('h038,k,3,0,2);
  write32('h020,0,15,0,2);
  for(i=0;i<40;i=i+1)begin read32('h100+4*i,d,0);if(d!==({16'd0,frozen}>>(i*32)&32'hffffffff))$fatal(1,"torn snapshot");end
  read32('h010,d,0);if(d!=8'h5a)$fatal(1,"result status");
  write32('h038,k,15,0,0);if(attention)$fatal(1,"ack");
 end
 // Abandon a command through transport reset, then drain it without publishing stale completion.
 write32('h034,1000,15,0,0);@(negedge clk);reset=1;repeat(2)@(negedge clk);reset=0;
 write32('h034,1001,15,0,2);wait(!box.busy);repeat(4)@(negedge clk);if(attention)$fatal(1,"abandoned result republished");
 write32('h034,1002,15,0,0);wait(attention);write32('h038,1002,15,0,0);
 if(issued!=18)$fatal(1,"lost or duplicate command count=%d",issued);
 $display("ALL_MAILBOX_PROTOCOL_PASS issued=%0d",issued);$finish;
 end
 initial begin #20000000;$fatal(1,"protocol watchdog");end
endmodule
