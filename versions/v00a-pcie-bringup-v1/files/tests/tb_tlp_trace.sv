`timescale 1ns/1ps
module tb_tlp_control;
 reg clk50=0;always #10 clk50=~clk50;reg reset_n=0;
 reg rx_valid=0,rx_first=0,rx_last=0;reg [63:0]rx_dat=0;reg [7:0]rx_be=0;wire rx_ready;
 wire tx_valid,tx_first,tx_last;wire [63:0]tx_dat;wire [7:0]tx_be;reg tx_ready=1;
 mcpu_tlp_boundary dut(.clk50(clk50),.reset_n(reset_n),.rx_valid(rx_valid),.rx_ready(rx_ready),.rx_first(rx_first),.rx_last(rx_last),.rx_dat(rx_dat),.rx_be(rx_be),.tx_valid(tx_valid),.tx_ready(tx_ready),.tx_first(tx_first),.tx_last(tx_last),.tx_dat(tx_dat),.tx_be(tx_be));
 integer trace_dummy=0;
 always @(posedge clk50) if(reset_n && $time<1000) $display("D %d rx %b%b hdr=%h src=%b%b addr=%h flush=%b hv=%b req=%b sel=%b slave=%b wb=%b%b%b ax=%b%b rv=%b tx=%b%b",$time,rx_valid,rx_ready,dut.depacketizer_header_extracter_source_payload_header,dut.bridge_source_valid,dut.bridge_source_ready,dut.bridge_source_payload_adr,dut.depacketizer_header_extracter_flush,dut.depacketizer_header_extracter_source_valid,dut.depacketizer_req_source_valid,dut.litepcieendpoint_sel1,dut.slave_source_valid,dut.bridge_bus_cyc,dut.bridge_bus_stb,dut.bridge_bus_ack,dut.ar_valid,dut.ar_ready,dut.r_valid,tx_valid,tx_ready);
 integer clock_count=0;reg stalled=0;reg[73:0]held;
 always@(posedge clk50)begin
  clock_count<=clock_count+1;
  if(reset_n)begin
   if(stalled&&(!tx_valid||{tx_first,tx_last,tx_be,tx_dat}!==held))$fatal(1,"TLP changed under backpressure");
   stalled<=tx_valid&&!tx_ready;held<={tx_first,tx_last,tx_be,tx_dat};
  end else stalled<=0;
 end
 always@(negedge clk50)tx_ready=(clock_count%7!=2&&clock_count%7!=3);
 reg[7:0]tag=0;integer writes=0,reads=0;
 task beat(input [63:0]dat,input [7:0]be,input first,input last);
 integer timeout;begin
  @(negedge clk50);rx_dat=dat;rx_be=be;rx_first=first;rx_last=last;rx_valid=1;timeout=0;
  do begin @(posedge clk50);timeout=timeout+1;if(timeout>5000)$fatal(1,"TLP ingress timeout");end while(!rx_ready);
  @(negedge clk50);rx_valid=0;rx_dat='hx;rx_be=0;rx_first=0;rx_last=0;
 end endtask
 task write32(input[31:0]address,input[31:0]data,input[3:0]enable);
 begin
  beat({16'h0100,tag,4'd0,enable,32'h40000001},8'hff,1,0);
  beat({data,address},8'hff,0,1);tag=tag+1;writes=writes+1;
 end endtask
 task read32(input[31:0]address,output[31:0]data);
 reg[31:0]dw[0:3];integer timeout,n,i;reg done;reg[7:0]expected_tag;
 begin
  expected_tag=tag;beat({16'h0100,tag,8'h0f,32'h00000001},8'hff,1,0);beat({32'd0,address},8'h0f,0,1);tag=tag+1;
  timeout=0;n=0;done=0;
  while(!done)begin
   @(posedge clk50);timeout=timeout+1;if(timeout>5000)$fatal(1,"completion timeout addr=%h",address);
   if(tx_valid&&tx_ready)begin
    for(i=0;i<2;i=i+1)if(tx_be[i*4+:4]!=0)begin if(n>=4)$fatal(1,"completion too long");dw[n]=tx_dat[i*32+:32];n=n+1;end
    if(tx_last)done=1;
   end
  end
  if(n!=4||dw[0]!==32'h4a000001||dw[1]!==32'h04000004||dw[2]!=={16'h0100,expected_tag,1'b0,address[6:0]})begin
   $display("CPL n=%0d addr=%h tag=%h dw=%h %h %h %h",n,address,expected_tag,dw[0],dw[1],dw[2],dw[3]);$fatal(1,"bad completion header");end
  data=dw[3];reads=reads+1;@(negedge clk50);
 end endtask
 reg[31:0]value;
 initial begin
 repeat(5)@(negedge clk50);reset_n=1;
 read32(0,value);$display("TLP_IDENTITY_READ=%h",value);if(value!==32'h3150434d)$fatal(1,"identity byte order");
 read32(4,value);if(value!=1)$fatal(1,"ABI");
 write32('h020,32'h12345678,15);read32('h020,value);if(value!==32'h12345678)$fatal(1,"write/read endian");
 write32('h020,32'habcdef01,5);read32('h020,value);if(value!==32'h12cd5601)$fatal(1,"TLP byte enables");
 $display("ALL_TLP_CONTROL_SMOKE_PASS reads=%0d writes=%0d",reads,writes);$finish;
 end
 initial begin #20000000;$fatal(1,"watchdog");end
endmodule
