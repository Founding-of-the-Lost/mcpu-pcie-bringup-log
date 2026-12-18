`timescale 1ns/1ps
module tb;
reg sys=0,source=0,run=0;integer half_period=8;reg[1:0]flags=0;wire[191:0]p;
always #10 sys=~sys;always begin #(half_period);if(run)source=~source;end
mcpu_oob_core #(.TICK_CYCLES(50),.MIN62(60),.MAX62(64),.MIN31(30),.MAX31(33))dut(sys,source,flags,p);
reg[15:0]old;
task check(input ok,input[255:0]msg);begin if(!ok)begin $display("FAIL %s",msg);$fatal;end end endtask
initial begin
 #5000;check(p[175:160]==0,"stopped clock none");check(p[39:38]==0,"no phantom high flags");run=1;#20000;
 check(p[143:128]>10&&p[159:144]==0,"62.5 distinguished");check(p[191:176]>10,"reset low progress qualified");
 flags[0]=1;#2000;old=p[191:176];#4000;check(p[191:176]==old,"reset high windows excluded");
 flags=2'b10;half_period=16;#16000;check(p[159:144]>10,"31.25 distinguished");check(p[39:38]==3&&p[41:40]==3,"flags high/low remembered");
 run=0;#2000;old=p[175:160];#4000;check(p[175:160]==old,"stopped windows held");
 check(p[31:0]==32'h4d43504f&&p[35:32]==11&&p[47:42]==0,"identity/reserved");
 $display("PASS OOB: stopped,62.5vs31.25,reset qualification,flags history,stop,identity");$finish;
end endmodule
