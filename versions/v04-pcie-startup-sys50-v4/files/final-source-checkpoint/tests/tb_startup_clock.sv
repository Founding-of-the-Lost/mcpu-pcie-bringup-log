`timescale 1ns/1ps
module tb;
reg c100=0,c50=0;always #5 c100=~c100;always #10 c50=~c50;
wire pd100,r100,pd50,r50,pddead,rdead;
pcie_s7_gtx_cpllpd_ovrd oldclock(c100,pd100,r100);
pcie_s7_gtx_cpllpd_ovrd newclock(c50,pd50,r50);
pcie_s7_gtx_cpllpd_ovrd stopped(1'b0,pddead,rdead);
integer n100=0,n50=0;real release100=0,release50=0,reset100=0,reset50=0,end100=0,end50=0;
always @(posedge c100)begin
 n100=n100+1;#1;
 if(pd100 !== (n100<96))$fatal(1,"old PD ordering %d",n100);
 if(r100 !== (n100>=120 && n100<128))$fatal(1,"old reset ordering %d",n100);
end
always @(posedge c50)begin
 n50=n50+1;#1;
 if(pd50 !== (n50<96))$fatal(1,"new PD ordering %d",n50);
 if(r50 !== (n50>=120 && n50<128))$fatal(1,"new reset ordering %d",n50);
end
always @(negedge pd100)release100=$realtime;
always @(negedge pd50)release50=$realtime;
always @(posedge r100)reset100=$realtime;
always @(posedge r50)reset50=$realtime;
always @(negedge r100)if($realtime>10)end100=$realtime;
always @(negedge r50)if($realtime>10)end50=$realtime;
initial begin
 #6000;
 if(pddead!==1 || rdead!==0)$fatal(1,"dead-clock negative control");
 if(release50!=2*release100 || reset50!=2*reset100 || end50!=2*end100)$fatal(1,"clock scaling");
 if(release50<=0 || reset50<=release50 || end50<=reset50)$fatal(1,"sequence order");
 $display("STARTUP_CLOCK_CHANGE_PASS old100 new50 all_cycle_levels preserved PD96 reset120to127 twice_elapsed_time stopped_clock_stays_powered_down");
 $display("TIMES_NS PD_RELEASE=%f,%f RESET_ASSERT=%f,%f RESET_END=%f,%f",release100,release50,reset100,reset50,end100,end50);$finish;
end
endmodule
