`timescale 1ns/1ps
module tb;
reg sys=0,tx=0,user=0,run_tx=0,run_user=0;integer tx_half=5;
always #10 sys=~sys;always begin #(tx_half);if(run_tx)tx=~tx;end
always #4 if(run_user)user=~user;
reg[15:0]flags=0;reg[5:0]state=0;wire[511:0]p;
mcpu_frequency_core #(.TICK_CYCLES(50),.REF100_MIN(98),.REF100_MAX(102),.REF125_MIN(123),.REF125_MAX(127))dut(sys,tx,user,flags,state,p);
reg[15:0]old_windows;reg[31:0]old_high,first_loss;
task check(input ok,input[255:0]msg);begin if(!ok)begin $display("FAIL %s",msg);$fatal;end end endtask
initial begin
 #5000;check(p[511:496]==0,"stopped windows absent");check(p[447:432]==0&&p[463:448]==0,"no phantom lock edges");
 run_tx=1;run_user=1;flags[1]=1;#20000;
 check(p[319:304]>10,"100MHz input bins");check(p[335:320]==0,"100MHz not125MHz");check(p[399:384]>10,"125MHz output bins");check(p[279:256]>=98&&p[279:256]<=102,"input peak count");check(p[359:336]>=123&&p[359:336]<=127,"output peak count");check(p[447:432]==1,"first lock rise");
 flags[1]=0;#200;old_high=p[431:400];first_loss=p[495:464];check(p[463:448]==1,"first lock fall");#2000;check(p[431:400]==old_high,"low lock stops accumulated cycles");
 tx_half=4;flags[1]=1;#15000;check(p[335:320]>10,"125MHz input distinguished");check(p[447:432]==2,"second lock rise");
 flags[1]=0;run_tx=0;run_user=0;#3000;old_windows=p[511:496];old_high=p[431:400];#4000;
 check(p[511:496]==old_windows,"stopped source no new windows");check(p[431:400]==old_high,"lock duration held");check(p[463:448]==2,"two losses remembered");check(p[495:464]==first_loss,"first loss not overwritten");
 // Force counter near modular wrap; following full windows still classify correctly.
 run_tx=1;@(negedge tx);dut.history.tx_count=24'hfffff0;dut.history.tx_gray=(24'hfffff0>>1)^24'hfffff0;#4000;check(p[335:320]>10,"bins survive modulo wrap");
 @(negedge sys);dut.ref_125_windows=16'hfffe;#5000;check(p[335:320]==16'hffff,"window counter saturates");
 check(p[31:0]==32'h4d435046&&p[39:32]==10,"new identity");
 $display("PASS frequency: stopped/start,100vs125 input,125 output,lock duration/edges/first loss,stop,resume,modulo,saturation");$finish;
end
endmodule
