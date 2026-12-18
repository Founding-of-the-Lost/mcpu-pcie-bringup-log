`timescale 1ns/1ps
module tb;
reg sys=0,tx=0,run_tx=0;always #10 sys=~sys;always #5 if(run_tx)tx=~tx;
reg [15:0]flags=0;reg[5:0]state=0;wire[255:0]p;
mcpu_history_core #(.TICK_CYCLES(10)) dut(sys,tx,flags,state,p);
reg[23:0]held;reg[31:0]when_stopped,first;integer i;reg[23:0]oldgray,x;
task check(input ok,input[255:0]msg);begin if(!ok)begin $display("FAIL %s",msg);$fatal;end end endtask
initial begin
 #1000;check(p[71:56]==0,"no phantom high flags");check(p[87:72]==16'hffff,"low flags recorded");check(!p[252],"stopped at powerup");
 flags=16'h0105;state=4;run_tx=1;#5000;
 check(p[252],"progress recorded");check(p[254],"cpll ever recorded");check(!p[253],"mmcm not yet");
 flags[1]=1;#1000;first=p[207:176];check(p[253],"mmcm lock remembered");flags[1]=0;state=8;#1000;
 check(!p[41],"mmcm live goes low");check(p[57],"mmcm high sticky");check(p[73],"mmcm low sticky");check(p[251:246]==4,"prior ltssm retained");
 run_tx=0;#1000;held=p[143:120];when_stopped=p[175:144];#6000;
 check(p[143:120]==held,"stopped counter fixed");check(p[175:144]==when_stopped,"last progress stops");check(p[119:88]>when_stopped,"independent time advances");
 run_tx=1;#2000;check(p[175:144]>when_stopped,"resume updates last progress");check(p[207:176]==first,"first lock time not overwritten");
 // Actual ref-domain Gray register must change exactly one bit per edge, including rollover.
 @(negedge tx);dut.tx_count=24'hfffffc;dut.tx_gray=(24'hfffffc>>1)^24'hfffffc;
 oldgray=dut.tx_gray;
 for(i=0;i<10;i=i+1)begin @(posedge tx);#1;x=dut.tx_gray^oldgray;check(x!=0&&((x&(x-1))==0),"Gray single-bit rollover");oldgray=dut.tx_gray;end
 @(negedge sys);dut.millis=32'hfffffffe;dut.divider=9;@(posedge sys);#1;check(dut.millis==32'hffffffff,"millis carry reaches max");repeat(10)@(posedge sys);#1;check(dut.millis==0,"millis 32-bit wraps");
 check(p[31:0]==32'h4d435048&&p[39:32]==8,"new identity");
 $display("PASS history: stopped/start/stop/resume, lock pulse, sticky flags, ordered timestamps, state transition, Gray rollover");$finish;
end
endmodule
