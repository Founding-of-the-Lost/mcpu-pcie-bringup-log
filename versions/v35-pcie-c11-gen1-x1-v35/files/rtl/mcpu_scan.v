// MCPU change-scan block (SCN1), mailbox offsets 0x400-0xFFF, MCPU clock domain.
// 256 KiB on-card buffer (64 banks x 1024 x 32 bit). Every write - from the on-card producer or
// from the host - is compared with the stored word; only a real value change is stored and marks
// its 64-byte line dirty. The first change to a line appends the line index to a dirty list,
// so the host can learn exactly which lines changed without reading the buffer.
//
// Registers (word access only):
//  0x400 R  'SCN1' (0x314e4353)
//  0x404 R  {8'd16 log2 words, 8'd4 log2 words/line, 15'd0, busy}
//  0x408 RW window base (word index; bits 15:9 used)   0x40c RW list base (entry index; bits 11:7 used)
//  0x410 R  dirty line count (0..4096)
//  0x414 RW producer writes per FRAME (24 bit)          0x418 RW producer xorshift32 state (nonzero)
//  0x41c RW producer value mask: new = old ^ (rand & mask)  (mask 0 -> writes that change nothing)
//  0x420 W  command: 1 FRAME, 2 CLEAR dirty set, 3 ZERO buffer + clear (rejected while busy)
//  0x424 R  frames   0x428 R writes seen   0x42c R words changed   0x430 R clocks of last command
//  0x600-0x7fc R  dirty list window (128 entries from list base), {20'd0, line}
//  0x800-0xffc RW data window (512 words from window base); host writes go through the same compare
// Reads complete one clock after the request (rdata/rerr valid in the following cycle).
// While busy, every write and every list/data-window read is rejected (err).
module mcpu_scan(
 input clk, input reset,
 input wr, input [11:0] wa, input [31:0] wd, output wr_err,
 input rd, input [11:0] ra, output reg [31:0] rdata, output reg rerr);
 localparam IDLE=0, P0=1, P1=2, ZERO=3, CL0=4, CL1=5;
 reg [2:0] st=IDLE;
 wire busy=st!=IDLE;
 reg [15:0] winbase=0; reg [11:0] listbase=0; reg [12:0] count=0;
 reg [23:0] kwrites=0, left=0; reg [31:0] x=32'h1; reg [31:0] mask=32'hffffffff;
 reg [31:0] frames=0, seen=0, changed=0, clocks=0, run=0;
 reg host=0; reg [31:0] hval=0, delta=0; reg [15:0] fa=0; reg [12:0] ci=0;
 function [31:0] xs(input [31:0] v); reg [31:0] t; begin t=v^(v<<13); t=t^(t>>17); xs=t^(t<<5); end endfunction
 wire [31:0] x1=xs(x), x2=xs(x1);
 // host decode
 wire hdata_w = wa>=12'h800, hdata_r = ra>=12'h800, hlist_r = ra>=12'h600 && ra<12'h800;
 wire [15:0] hwaddr = {winbase[15:9], wa[10:2]}, hraddr = {winbase[15:9], ra[10:2]};
 wire [11:0] hlistaddr = {listbase[11:7], ra[8:2]};
 wire reg_w = wa==12'h408||wa==12'h40c||wa==12'h414||wa==12'h418||wa==12'h41c||wa==12'h420;
 assign wr_err = busy || !(hdata_w || reg_w) || (wa==12'h420 && (wd==0 || wd>3)) || (wa==12'h418 && wd==0);
 // ---- data banks ----
 wire start_host = wr && !wr_err && hdata_w;
 wire [15:0] raddr = st==IDLE ? (start_host ? hwaddr : hraddr) : x1[15:0];
 wire data_re = (st==P0) || (st==IDLE && (start_host || (rd && hdata_r)));
 reg [5:0] rbank=0; wire [2047:0] douts;
 wire [31:0] old = douts[rbank*32+:32];
 wire [31:0] nv = host ? hval : old ^ delta;
 wire do_change = st==P1 && nv!=old;
 wire zero_w = st==ZERO && ci<13'd1024;
 genvar g;
 generate for (g=0; g<64; g=g+1) begin : bank
  reg [31:0] mem [0:1023]; reg [31:0] q=0; integer i;
  initial for (i=0;i<1024;i=i+1) mem[i]=0;
  assign douts[g*32+:32]=q;
  always @(posedge clk) begin
   if ((do_change && fa[15:10]==g) || zero_w) mem[zero_w ? ci[9:0] : fa[9:0]] <= zero_w ? 32'd0 : nv;
   if (data_re && raddr[15:10]==g) q <= mem[raddr[9:0]];
  end
 end endgenerate
 // ---- dirty bits and dirty list ----
 reg dirty [0:4095]; reg dirty_q=0;
 reg [11:0] list [0:4095]; reg [11:0] list_q=0; integer j;
 initial for (j=0;j<4096;j=j+1) begin dirty[j]=0; list[j]=0; end
 wire dirty_re = data_re;
 wire set_dirty = do_change && !dirty_q;
 wire [11:0] clear_line = list_q;
 always @(posedge clk) begin
  if (dirty_re) dirty_q <= dirty[raddr[15:4]];
  if (set_dirty) dirty[fa[15:4]] <= 1'b1;
  else if (st==ZERO) dirty[ci[11:0]] <= 1'b0;
  else if (st==CL1) dirty[clear_line] <= 1'b0;
  if (set_dirty) list[count[11:0]] <= fa[15:4];
  if (st==CL0 || (st==IDLE && rd && hlist_r)) list_q <= list[st==CL0 ? ci[11:0] : hlistaddr];
 end
 // ---- control ----
 reg [11:0] ra_q=0; reg rsel_list=0, rsel_data=0, rbad=0;
 always @(posedge clk) begin
  if (reset) begin
   st<=IDLE; // buffer, dirty set and list survive transport reset (a reset mid-command leaves it partial: ZERO)
  end else begin
   if (busy) run<=run+1;
   case (st)
    IDLE: begin
     if (wr && !wr_err) begin
      case (wa)
       12'h408: winbase<=wd[15:0];
       12'h40c: listbase<=wd[11:0];
       12'h414: kwrites<=wd[23:0];
       12'h418: x<=wd;
       12'h41c: mask<=wd;
       12'h420: begin
        run<=1;
        if (wd==1) begin if (kwrites!=0) begin left<=kwrites; host<=0; st<=P0; end else clocks<=1; end
        else if (wd==2) begin ci<=0; st<=CL0; end
        else begin ci<=0; st<=ZERO; end
       end
       default: begin host<=1; hval<=wd; fa<=hwaddr; rbank<=hwaddr[15:10]; run<=1; st<=P1; end // data window
      endcase
     end
     if (rd && hdata_r) rbank<=hraddr[15:10];
    end
    P0: begin fa<=x1[15:0]; rbank<=x1[15:10]; delta<=x2&mask; x<=x2; st<=P1; end
    P1: begin
     seen<=seen+1;
     if (nv!=old) begin changed<=changed+1; if (!dirty_q) count<=count+1; end
     if (host || left==1) begin st<=IDLE; if (!host) begin frames<=frames+1; clocks<=run+1; end end
     else begin left<=left-1; st<=P0; end
    end
    ZERO: begin ci<=ci+1; if (ci==13'd4095) begin count<=0; st<=IDLE; clocks<=run+1; end end
    CL0: begin if (ci==count) begin count<=0; st<=IDLE; clocks<=run+1; end else st<=CL1; end
    CL1: begin ci<=ci+1; st<=CL0; end
   endcase
  end
  // read response (registered request; data valid next cycle)
  ra_q<=ra; rsel_list<=rd && hlist_r; rsel_data<=rd && hdata_r;
  rbad<= rd && (((hdata_r||hlist_r) && busy) || (!hdata_r && !hlist_r && (ra[1:0]!=0 || ra>12'h430)));
 end
 always @* begin
  rerr=rbad; rdata=0;
  if (rsel_data) rdata=old;
  else if (rsel_list) rdata={20'd0,list_q};
  else case (ra_q)
   12'h400: rdata=32'h314e4353;
   12'h404: rdata={8'd16,8'd4,14'd0,1'b1,busy}; // v35: bit1 = multi-DWORD MMIO reads supported
   12'h408: rdata={16'd0,winbase};
   12'h40c: rdata={20'd0,listbase};
   12'h410: rdata={19'd0,count};
   12'h414: rdata={8'd0,kwrites};
   12'h418: rdata=x;
   12'h41c: rdata=mask;
   12'h424: rdata=frames;
   12'h428: rdata=seen;
   12'h42c: rdata=changed;
   12'h430: rdata=clocks;
   default: rdata=0;
  endcase
 end
endmodule
