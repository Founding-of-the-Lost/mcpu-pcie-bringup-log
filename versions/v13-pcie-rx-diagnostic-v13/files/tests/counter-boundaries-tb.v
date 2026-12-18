`timescale 1ns/1ps
module counter_boundaries_tb;
reg sys_clk=0,pipe_clk=0,ref_clk=0,pipe_run=0,ref_run=0;
always #10 sys_clk=~sys_clk;
always #4 if(pipe_run)pipe_clk=~pipe_clk;else pipe_clk=0;
always #10 if(ref_run)ref_clk=~ref_clk;else ref_clk=0;
reg[7:0]flags=8'h12;wire[511:0]p;
mcpu_rx_diagnostic_core #(.TICK_CYCLES(100),.REF50_MIN(98),.REF50_MAX(102))dut(
 .sys_clk(sys_clk),.pipe_clk(pipe_clk),.ref_clk(ref_clk),.pipe_flags(flags),
 .cpll_lost(2'b0),.config_flags(8'h01),.payload(p));
integer i;
initial begin
 #1;dut.pipe_cycles=32'hfffffffc;dut.pipe_gray=(32'hfffffffc>>1)^32'hfffffffc;
 dut.ref_count=24'hfffffc;dut.ref_gray=(24'hfffffc>>1)^24'hfffffc;
 dut.event_count[1]=16'h000f;dut.event_gray[1]=(16'h000f>>1)^16'h000f;
 repeat(8)@(posedge sys_clk);#1;
 if(p[255:224]!==32'hfffffffc||p[287:272]!==16'h000f)$fatal(1,"seed not coherent");
 // Align the sampled prior to the same actual source state before measuring.
 @(negedge sys_clk);dut.ref_prior=24'hfffffc;dut.divider=0;
 pipe_run=1;repeat(4)@(posedge pipe_clk);@(negedge pipe_clk);pipe_run=0;
 ref_run=1;repeat(4)@(posedge ref_clk);@(negedge ref_clk);ref_run=0;
 repeat(8)@(posedge sys_clk);#1;
 if(p[255:224]!==0)$fatal(1,"PIPE32 modulo wrap wrong");
 repeat(100)@(posedge sys_clk);#1;
 if(p[111:88]!==4||p[135:112]!==4||p[151:136]!==1)$fatal(1,"ref24 wrap not exactly4 cycles");
 flags=8'h16;pipe_run=1;@(posedge pipe_clk);@(negedge pipe_clk);pipe_run=0;
 repeat(8)@(posedge sys_clk);#1;
 if(p[287:272]!==16'h0010)$fatal(1,"event Gray carry 000f to0010 failed");
 $display("PASS: coherent PIPE32/ref24 rollover and event16 Gray carry");$finish;
end
initial begin #100000;$fatal(1,"timeout");end
endmodule
