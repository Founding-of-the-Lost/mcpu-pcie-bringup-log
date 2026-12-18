`timescale 1ns/1ps
module tb_mailbox_engine;
 `include "ports.svh"
 fabric_engine engine(clk,cmd_valid,cmd_ready,cmd_op,cmd_flags,cmd_args,engine_done,engine_status,engine_snapshot);
 reg [191:0] packet,raw_packet;reg [1279:0] expected,raw_expected;reg [31:0] value;reg [1279:0] got;
 integer f,r,i,n=0,total=0,loops;reg [1023:0] fixture;
 function [15:0] crc(input [159:0] data);reg [15:0] c;integer j,k;begin c=16'hffff;for(j=0;j<20;j=j+1)begin c=c^{data[j*8+:8],8'd0};for(k=0;k<8;k=k+1)c=c[15]?(c<<1)^16'h1021:c<<1;end crc=c;end endfunction
 initial begin
 if(!$value$plusargs("fixture=%s",fixture))begin f=$fopen("fixture-name.txt","r");if(!f)$fatal(1,"missing fixture selector");r=$fscanf(f,"%s",fixture);$fclose(f);if(r!=1)$fatal(1,"bad fixture selector");end
 f=$fopen(fixture,"r");if(!f)$fatal(1,"missing file");
 read32(0,value,0);if(value!=32'h3150434d)$fatal(1,"identity");
 wait(cmd_ready);
 while(!$feof(f))begin
  r=$fscanf(f,"%h %h\n",raw_packet,raw_expected);
  if(r==2)begin
   for(i=0;i<24;i=i+1)packet[i*8+:8]=raw_packet[(23-i)*8+:8];
   for(i=0;i<160;i=i+1)expected[i*8+:8]=raw_expected[(159-i)*8+:8];
   if(packet[23:16]==10&&crc(packet[175:16])==packet[191:176])begin
    write32('h020,{16'd0,packet[47:40],packet[31:24]},15,(n%5)-2,0);
    for(i=0;i<4;i=i+1)write32('h024+i*4,packet[48+i*32+:32],15,(n%3)-1,0);
    write32('h034,n,15,0,0);
    loops=0;while(!attention)begin @(negedge clk);loops=loops+1;if(loops>1000000)$fatal(1,"completion timeout");end
    read32('h00c,value,0);if(value!=n)$fatal(1,"sequence");
    read32('h010,value,0);if(value!=expected[55:48])$fatal(1,"engine status");
    for(i=0;i<40;i=i+1)begin read32('h100+i*4,value,0);got[i*32+:32]=value;end
    if(got[1279:1264]!==0)$fatal(1,"padding");
    got[39:32]=packet[39:32];got[47:40]=packet[31:24];got[55:48]=expected[55:48];
    if(got[1263:0]!==expected[1263:0])$fatal(1,"snapshot mismatch n=%d op=%d",n,packet[31:24]);
    write32('h038,n,15,-1,0);if(attention)$fatal(1,"ack failed");n=n+1;
   end
   total=total+1;
  end
 end
 if(n<100)$fatal(1,"insufficient fixtures");$display("ALL_MAILBOX_ENGINE_FIXTURES_PASS total=%0d engine=%0d",total,n);$finish;
 end
 initial begin #2000000000;$fatal(1,"watchdog");end
endmodule
