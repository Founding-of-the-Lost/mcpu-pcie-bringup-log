`timescale 1ns/1ps
module tb_cdc_control;
 parameter PCIE_HALF=3,SYS_HALF=11;reg pcie_clk=0;always #PCIE_HALF pcie_clk=~pcie_clk;
 reg clk50=0;always #SYS_HALF clk50=~clk50;reg reset_n=0,phy_reset=0;
 reg rx_valid=0,rx_first=0,rx_last=0;reg [63:0]rx_dat=0;reg [7:0]rx_be=0;wire rx_ready;
 wire tx_valid,tx_first,tx_last;wire [63:0]tx_dat;wire [7:0]tx_be;reg tx_ready=1;
 mcpu_cdc_boundary dut(.pcie_clk(pcie_clk),.clk50(clk50),.reset_n(reset_n),.phy_reset(phy_reset),.rx_valid(rx_valid),.rx_ready(rx_ready),.rx_first(rx_first),.rx_last(rx_last),.rx_dat(rx_dat),.rx_be(rx_be),.tx_valid(tx_valid),.tx_ready(tx_ready),.tx_first(tx_first),.tx_last(tx_last),.tx_dat(tx_dat),.tx_be(tx_be));
 integer clock_count=0;reg stalled=0;reg[73:0]held;
 always@(posedge pcie_clk)begin
  clock_count<=clock_count+1;
  if(reset_n)begin
   if(stalled&&(!tx_valid||{tx_first,tx_last,tx_be,tx_dat}!==held))$fatal(1,"TLP changed under backpressure");
   stalled<=tx_valid&&!tx_ready;held<={tx_first,tx_last,tx_be,tx_dat};
  end else stalled<=0;
 end
 always@(negedge pcie_clk)tx_ready=(clock_count%7!=2&&clock_count%7!=3);
 reg[9:0]read_length=1;reg expect_error=0;reg[7:0]tag=0;integer writes=0,reads=0;
 task beat(input [63:0]dat,input [7:0]be,input first,input last);
 integer timeout;begin
  @(negedge pcie_clk);rx_dat=dat;rx_be=be;rx_first=first;rx_last=last;rx_valid=1;timeout=0;
  do begin @(posedge pcie_clk);timeout=timeout+1;if(timeout>5000)$fatal(1,"TLP ingress timeout");end while(!rx_ready);
  @(negedge pcie_clk);rx_valid=0;rx_dat='hx;rx_be=0;rx_first=0;rx_last=0;
 end endtask
 task write32(input[31:0]address,input[31:0]data,input[3:0]enable);
 begin
  beat({16'h0100,tag,4'd0,enable,32'h40000001},8'hff,1,0);
  beat({data,address},8'hff,0,1);tag=tag+1;writes=writes+1;
 end endtask
 task read32(input[31:0]address,output[31:0]data);
 reg[31:0]dw[0:3];integer timeout,n,i;reg done;reg[7:0]expected_tag;
 begin
  expected_tag=tag;beat({16'h0100,tag,8'h0f,{22'd0,read_length}},8'hff,1,0);beat({32'd0,address},8'h0f,0,1);tag=tag+1;
  timeout=0;n=0;done=0;
  while(!done)begin
   @(posedge pcie_clk);timeout=timeout+1;if(timeout>5000)$fatal(1,"completion timeout addr=%h",address);
   if(tx_valid&&tx_ready)begin
    for(i=0;i<2;i=i+1)if(tx_be[i*4+:4]!=0)begin if(n>=4)$fatal(1,"completion too long");dw[n]=tx_dat[i*32+:32];n=n+1;end
    if(tx_last)done=1;
   end
  end
  if(expect_error)begin
   if(n!=3||dw[0]!==32'h0a000000||dw[1]!==32'h04002000||dw[2]!=={16'h0100,expected_tag,8'd0})$fatal(1,"bad UR completion %h %h %h n=%d",dw[0],dw[1],dw[2],n);
   data=0;
  end else begin
  if(n!=4||dw[0]!==32'h4a000001||dw[1]!==32'h04000004||dw[2]!=={16'h0100,expected_tag,1'b0,address[6:0]})begin
   $display("CPL n=%0d addr=%h tag=%h dw=%h %h %h %h",n,address,expected_tag,dw[0],dw[1],dw[2],dw[3]);$fatal(1,"bad completion header");end
  data=dw[3];end reads=reads+1;@(negedge pcie_clk);
 end endtask
 reg[31:0]value,model,testword;integer mask,j,k,f,r,i,n=0,total=0,loops;reg[191:0]packet,raw_packet;reg[1279:0]expected,raw_expected,got;reg[1023:0]fixture;
 function [15:0]crc(input[159:0]data);reg[15:0]c;integer j,k;begin c=16'hffff;for(j=0;j<20;j=j+1)begin c=c^{data[j*8+:8],8'd0};for(k=0;k<8;k=k+1)c=c[15]?(c<<1)^16'h1021:c<<1;end crc=c;end endfunction
 initial begin
 repeat(5)@(negedge pcie_clk);reset_n=1;repeat(16)@(negedge clk50);
 read32(0,value);$display("TLP_IDENTITY_READ=%h",value);if(value!==32'h3150434d)$fatal(1,"identity byte order");
 read32(4,value);if(value!=1)$fatal(1,"ABI");
 write32('h020,32'h12345678,15);read32('h020,value);if(value!==32'h12345678)$fatal(1,"write/read endian");
 write32('h020,32'habcdef01,5);read32('h020,value);if(value!==32'h12cd5601)$fatal(1,"TLP byte enables");
 model=0;write32('h024,model,15);
 for(mask=0;mask<16;mask=mask+1)for(j=0;j<4;j=j+1)begin
  testword=32'habcdef01^(32'h1020304*j);
  write32('h024,testword,mask);
  for(k=0;k<4;k=k+1)if(mask&(1<<k))model[k*8+:8]=testword[k*8+:8];
  read32('h024,value);if(value!==model)$fatal(1,"strobe mask=%h got=%h expected=%h",mask,value,model);
 end
 expect_error=1;read32('h03c,value);read_length=2;read32(0,value);read_length=1;expect_error=0;read32(0,value);if(value!==32'h3150434d)$fatal(1,"recovery after UR");
 beat({16'h0100,tag,8'hff,32'h40000002},8'hff,1,0);beat({32'hdeadbeef,32'h020},8'hff,0,0);beat({32'd0,32'h0badc0de},8'h0f,0,1);tag=tag+1;
 read32('h020,value);if(value!==32'h12cd5601)$fatal(1,"unsupported burst write changed control");
 value=0;loops=0;while(!value[2])begin read32(8,value);loops=loops+1;if(loops>100000)$fatal(1,"pre-reset readiness");end
 write32('h020,0,15);write32('h034,32'hdeadbeef,15);
 value=0;loops=0;while(!value[1])begin read32(8,value);loops=loops+1;if(loops>100000)$fatal(1,"pre-reset completion");end
 #3;phy_reset=1;#7;phy_reset=0;repeat(16)@(negedge clk50);
 read32(8,value);if(value[1:0]!==0)$fatal(1,"PHY reset failed to clear pending result");
 read32('h00c,value);if(value!==32'hdeadbeef)$fatal(1,"reset changed retained sequence metadata");
 read32('h024,value);if(value!==model)$fatal(1,"reset changed retained staging");
 expect_error=1;read32('h100,value);expect_error=0;
 if(!$value$plusargs("fixture=%s",fixture))begin f=$fopen("fixture-name.txt","r");if(!f)$fatal(1,"missing fixture selector");r=$fscanf(f,"%s",fixture);$fclose(f);end
 f=$fopen(fixture,"r");if(!f)$fatal(1,"missing fixture");
 while(!$feof(f))begin
  r=$fscanf(f,"%h %h\n",raw_packet,raw_expected);
  if(r==2)begin
   for(i=0;i<24;i=i+1)packet[i*8+:8]=raw_packet[(23-i)*8+:8];
   for(i=0;i<160;i=i+1)expected[i*8+:8]=raw_expected[(159-i)*8+:8];
   if(packet[23:16]==10&&crc(packet[175:16])==packet[191:176])begin
    loops=0;value=0;while(!value[2]||value[1:0]!=0)begin read32(8,value);loops=loops+1;if(loops>100000)$fatal(1,"engine readiness timeout n=%d status=%h",n,value);end
    write32('h020,{16'd0,packet[47:40],packet[31:24]},15);
    for(i=0;i<4;i=i+1)write32('h024+i*4,packet[48+i*32+:32],15);
    write32('h034,n,15);
    loops=0;value=0;while(!value[1])begin read32(8,value);loops=loops+1;if(loops>100000)$fatal(1,"engine completion timeout n=%d op=%d status=%h",n,packet[31:24],value);end
    read32('h00c,value);if(value!=n)$fatal(1,"sequence");
    read32('h010,value);if(value!=expected[55:48])$fatal(1,"engine status");
    for(i=0;i<40;i=i+1)begin read32('h100+i*4,value);got[i*32+:32]=value;end
    if(got[1279:1264]!==0)$fatal(1,"padding");
    got[39:32]=packet[39:32];got[47:40]=packet[31:24];got[55:48]=expected[55:48];
    if(got[1263:0]!==expected[1263:0])$fatal(1,"snapshot mismatch n=%d op=%d",n,packet[31:24]);
    if(n%37==0)begin write32('h038,n+1,15);read32(8,value);if(!value[1])$fatal(1,"wrong ACK cleared result");end
    write32('h038,n,15);read32(8,value);if(value[1])$fatal(1,"ACK failed");n=n+1;
   end total=total+1;
  end
 end
 if(n<100)$fatal(1,"insufficient fixtures");$display("ALL_CDC_CONTROL_PASS rows=%0d engine=%0d reads=%0d writes=%0d",total,n,reads,writes);$finish;
 end
 initial begin #2000000000;$fatal(1,"watchdog");end
endmodule
