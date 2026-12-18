`timescale 1ns/1ps
// Replays a UART-recorded C11 campaign through mcpu_axil_mailbox + fabric_engine using the
// same register sequence as mcpupcie.exe, and compares the rebuilt 158-byte reply.
module tb_mailbox_replay;
integer N;reg[31:0] count[0:0];
reg clk=0;always #10 clk=~clk;
reg reset=1;
reg [11:0] awaddr=0,araddr=0;reg awvalid=0,wvalid=0,bready=1,arvalid=0,rready=1;reg[31:0] wdata=0;reg[3:0] wstrb=0;
wire awready,wready,bvalid,arready,rvalid;wire[1:0] bresp,rresp;wire[31:0] rdata;
wire cmd_valid,cmd_ready,done,attention;wire[7:0] op,flags,status;wire[127:0] args;wire[1263:0] snap;
mcpu_axil_mailbox mb(clk,reset,awaddr,awvalid,awready,wdata,wstrb,wvalid,wready,bresp,bvalid,bready,
  araddr,arvalid,arready,rdata,rresp,rvalid,rready,cmd_valid,cmd_ready,op,flags,args,done,status,snap,attention);
fabric_engine eng(clk,cmd_valid,cmd_ready,op,flags,args,done,status,snap);
task wr(input[11:0] a,input[31:0] d);begin
 @(negedge clk);awaddr=a;wdata=d;wstrb=15;awvalid=1;wvalid=1;
 fork begin while(!(awvalid&&awready))@(posedge clk); @(negedge clk) awvalid=0;end
      begin while(!(wvalid&&wready))@(posedge clk); @(negedge clk) wvalid=0;end join
 while(!bvalid)@(posedge clk);
 if(bresp!==0)$fatal(1,"write 0x%h slverr",a);
 @(negedge clk);end endtask
task rd(input[11:0] a,output[31:0] d);begin
 @(negedge clk);araddr=a;arvalid=1;
 while(!arready)@(posedge clk); @(negedge clk) arvalid=0;
 while(!rvalid)@(posedge clk);
 if(rresp!==0)$fatal(1,"read 0x%h slverr",a);
 d=rdata;@(negedge clk);end endtask
reg [1415:0] vec[0:2047];reg[1415:0] v;reg[31:0] x,seq;reg[7:0] got[0:157];
integer i,k,b,bad=0,badcmd=0,polls;
initial begin
 $readmemh("count.hex",count);N=count[0];if(N<1||N>2048)$fatal(1,"count");$readmemh("vectors.hex",vec,0,N-1);
 repeat(8)@(posedge clk);reset=0;
 rd(0,x);if(x!==32'h3150434d)$fatal(1,"magic");rd(4,x);if(x!==1)$fatal(1,"abi");
 for(i=0;i<N;i=i+1)begin
  v=vec[i];seq=v[15:8];
  polls=0;rd(8,x);while(x[1:0]!==0||!x[2])begin polls=polls+1;if(polls>2000000)$fatal(1,"cmd %0d: never idle 0x%h",i,x);rd(8,x);end
  wr(12'h20,{16'd0,v[23:16],v[7:0]});
  for(k=0;k<4;k=k+1)wr(12'h24+4*k,v[24+32*k+:32]);
  rd(8,x);wr(12'h34,seq);
  polls=0;x=0;while(!x[1])begin rd(8,x);polls=polls+1;end
  rd(12'h0c,x);if(x!==seq)$fatal(1,"cmd %0d seq",i);
  rd(12'h10,x);
  for(k=0;k<40;k=k+1)begin rd(12'h100+4*k,x);for(b=0;b<4;b=b+1)if(4*k+b<158)got[4*k+b]=x[8*b+:8];end
  rd(12'h10,x);got[4]=seq;got[5]=v[7:0];got[6]=x[7:0];
  if(got[0]!==8'h4d||got[7]!==8'd10)$fatal(1,"cmd %0d: not MCN8/ABI10",i);
  wr(12'h38,seq);rd(8,x);if(x[1])$fatal(1,"cmd %0d: ack ignored",i);
  b=0;for(k=0;k<158;k=k+1)if(got[k]!==v[152+8*k+:8])begin
   if(b==0&&badcmd<20)$display("MISMATCH cmd %0d op %0d byte %0d got %h want %h",i,v[7:0],k,got[k],v[152+8*k+:8]);b=b+1;end
  if(b)begin badcmd=badcmd+1;bad=bad+b;end
  if(i%200==0)$display("progress %0d/%0d mismatched_cmds=%0d",i,N,badcmd);
 end
 if(badcmd)begin $display("MAILBOX_REPLAY_FAIL commands=%0d mismatched=%0d bytes=%0d",N,badcmd,bad);$finish;end
 $display("ALL_MAILBOX_REPLAY_PASS commands=%0d all 158 reply bytes identical",N);$finish;
end
endmodule


