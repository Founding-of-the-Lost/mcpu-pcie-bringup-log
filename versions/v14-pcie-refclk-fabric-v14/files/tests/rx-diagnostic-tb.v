`timescale 1ns/1ps
module rx_diagnostic_tb;
reg sys_clk=0,pipe_clk=0,ref_clk=0,pipe_run=1,ref_run=1;
always #10 sys_clk=~sys_clk;
always #4 if(pipe_run)pipe_clk=~pipe_clk;else pipe_clk=0;
always #10 if(ref_run)ref_clk=~ref_clk;else ref_clk=0;
reg[7:0]flags=8'h12;reg[1:0]lost=0;wire[511:0]p;
mcpu_rx_diagnostic_core #(.TICK_CYCLES(100),.REF50_MIN(98),.REF50_MAX(102))dut(
 .sys_clk(sys_clk),.pipe_clk(pipe_clk),.ref_clk(ref_clk),.pipe_flags(flags),
 .cpll_lost(lost),.config_flags(8'h01),.payload(p));
integer failures=0;reg[31:0]frozen_cycles;reg[23:0]saved_max;reg[15:0]saved_windows;
task check(input condition,input[255:0]name);begin
 if(!condition)begin $display("FAIL %0s t=%0t",name,$time);failures=failures+1;end
end endtask
initial begin
 repeat(650)@(posedge sys_clk);#1;
 check(p[31:0]==32'h4d435052&&p[39:32]==13,"packet identity");
 check(p[47:40]==1,"detector clock config bit");
 check(p[167:152]>=5,"sustained 50MHz control windows");
 check(p[135:112]<=102&&p[135:112]>=98,"50MHz peak tolerance");
 check(p[287:272]==0&&p[303:288]==0&&p[319:304]==0,"quiet counts zero");
 // Entire assertion spans t=16..24 modulo40, between sys posedges10/30.
 @(negedge pipe_clk);while(($time%40)!=16)@(negedge pipe_clk);
 flags=8'h6f;
 @(negedge pipe_clk);flags=8'h12;pipe_run=0;
 repeat(8)@(posedge sys_clk);#1;
 check(p[271:256]==1,"single-cycle detect rise retained");
 check(p[287:272]==1,"8ns PHYSTATUS retained after PIPE stop");
 check(p[303:288]==1&&p[319:304]==1,"single valid and active cycles");
 check(p[327:320]==8'h08,"PHYSTATUS-qualified status011 mask");
 check(p[343:328]==1&&p[359:344]==0,"local status011 decode");
 check(p[210]&&p[211]&&p[208],"PIPE sticky pulse flags");
 check(p[391:360]!=0&&p[423:392]!=0,"first event timestamps recorded");
 frozen_cycles=p[255:224];repeat(200)@(posedge sys_clk);#1;
 check(p[255:224]==frozen_cycles&&p[287:272]==1,"retention while PIPE stopped");
 // Resume for one event with rawRXSTATUS010. Stop again immediately.
 flags=8'h56;pipe_run=1;@(posedge pipe_clk);@(negedge pipe_clk);flags=8'h12;pipe_run=0;
 repeat(8)@(posedge sys_clk);#1;
 check(p[287:272]==2&&p[327:320]==8'h0c,"second raw status captured");
 check(p[343:328]==1&&p[359:344]==1,"other-status count distinct");
 check(p[255:224]==frozen_cycles+1,"PIPE cycle count resumes exactly");
 // Ref stop: past values retained, current full-window delta becomes zero.
 @(negedge ref_clk);ref_run=0;repeat(320)@(posedge sys_clk);#1;
 check(p[511:488]==0,"stopped ODIV2 current delta zero");
 saved_max=p[135:112];saved_windows=p[167:152];
 repeat(220)@(posedge sys_clk);#1;
 check(p[135:112]==saved_max&&p[167:152]==saved_windows,"stopped ref history stable");
 ref_run=1;repeat(420)@(posedge sys_clk);#1;
 check(p[167:152]>=saved_windows+3&&p[511:488]>=98,"ref resumes positive control");
 // Independent sys-clock loss flags; initial false is excluded until sync valid.
 lost=2'b11;repeat(5)@(posedge sys_clk);#1;
 check(p[85:80]==6'b111111,"loss current and both historical states");
 // Controlled near-saturation stimuli test the same increment/Gray path.
 dut.event_count[1]=16'hfffe;dut.event_gray[1]=(16'hfffe>>1)^16'hfffe;
 flags=8'h16;pipe_run=1;repeat(4)@(posedge pipe_clk);@(negedge pipe_clk);pipe_run=0;
 repeat(8)@(posedge sys_clk);#1;
 check(p[287:272]==16'hffff,"event counter saturates without wrap");
 dut.ref_nonzero=16'hffff;dut.ref_50windows=16'hffff;
 repeat(220)@(posedge sys_clk);#1;
 check(p[151:136]==16'hffff&&p[167:152]==16'hffff,"window counters saturate");
 $display("PAYLOAD_HEX=%0128h",p);
 if(failures)$fatal(1,"%0d failures",failures);
 $display("PASS: native PIPE pulses, status, stop/resume, reference control, saturation");$finish;
end
initial begin #1000000;$fatal(1,"timeout");end
endmodule
