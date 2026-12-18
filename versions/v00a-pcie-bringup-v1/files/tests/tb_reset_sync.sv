`timescale 1ns/1ps
module tb_reset_sync;
 reg clk=0,clock_enable=1,reset_n=1;wire reset;
 always #10 if(clock_enable)clk=~clk;
 mcpu_reset_sync dut(clk,reset_n,reset);
 integer phase,i,n=0;
 task release_check;
 begin
  for(i=1;i<=3;i=i+1)begin @(posedge clk);#1;if(reset!==(i<3))$fatal(1,"release edge=%d reset=%b",i,reset);end
  @(negedge clk);#1;if(reset!==0)$fatal(1,"release stability");
 end endtask
 initial begin
  #1;if(reset!==1)$fatal(1,"unsafe initial state");release_check();
  for(phase=1;phase<20;phase=phase+1)begin
   @(negedge clk);#(phase);reset_n=0;#0.001;if(reset!==1)$fatal(1,"async assert phase=%d",phase);
   #1;reset_n=1;release_check();n=n+1;
  end
  @(negedge clk);clock_enable=0;#3;reset_n=0;#0.001;if(reset!==1)$fatal(1,"assert with stopped clock");
  #3;reset_n=1;#100;if(reset!==1)$fatal(1,"release without clock");clock_enable=1;release_check();
  @(negedge clk);reset_n=0;#1;reset_n=1;@(posedge clk);#1;reset_n=0;#1;reset_n=1;release_check();
  $display("ALL_RESET_SYNC_PASS phases=%0d stopped_clock=1 reassertion=1",n);$finish;
 end
 initial begin #100000;$fatal(1,"watchdog");end
endmodule
