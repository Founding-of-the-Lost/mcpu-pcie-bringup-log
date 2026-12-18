module refmon_core #(parameter TICK=50000)(input sys_clk,input ref_clk,input usr_clk,output[255:0]payload);
reg[31:0]ref_count=0,usr_count=0,ref_gray=0,usr_gray=0;
wire[31:0]ref_next=ref_count+1'b1,usr_next=usr_count+1'b1;
always @(posedge ref_clk)begin ref_count<=ref_next;ref_gray<=ref_next^(ref_next>>1);end
always @(posedge usr_clk)begin usr_count<=usr_next;usr_gray<=usr_next^(usr_next>>1);end
(*ASYNC_REG="TRUE"*)reg[31:0]r0=0,r1=0,u0=0,u1=0;
function[31:0]ungray(input[31:0]g);integer i;begin ungray[31]=g[31];for(i=30;i>=0;i=i-1)ungray[i]=ungray[i+1]^g[i];end endfunction
wire[31:0]rb=ungray(r1),ub=ungray(u1);reg[31:0]prev_r=0,prev_u=0,ref_last=0,ref_max=0,ref_good=0,usr_last=0,usr_max=0,millis=0;reg[15:0]divider=0;reg ref_ever=0,usr_ever=0;
wire[31:0]rd=rb-prev_r,ud=ub-prev_u;
always @(posedge sys_clk)begin
 r0<=ref_gray;r1<=r0;u0<=usr_gray;u1<=u0;
 if(divider==TICK-1)begin
  divider<=0;millis<=millis+1'b1;prev_r<=rb;prev_u<=ub;ref_last<=rd;usr_last<=ud;
  if(rd>ref_max)ref_max<=rd;if(ud>usr_max)usr_max<=ud;
  if(rd!=0)ref_ever<=1;if(ud!=0)usr_ever<=1;
  if(rd>=2*TICK-(TICK/10+2)&&rd<=2*TICK+(TICK/10+2))ref_good<=ref_good+1'b1;
 end else divider<=divider+1'b1;
end
assign payload={{14'b0,usr_ever,ref_ever},usr_max,usr_last,ref_good,ref_max,ref_last,millis,8'h64,8'd20,32'h4d435043};
endmodule
module refmon_probe(input sys_clk,input ref_clk,input usr_clk,input jtag_clk);
wire[255:0]payload;wire cap,shift,sel,tdo;
refmon_core core(.sys_clk(sys_clk),.ref_clk(ref_clk),.usr_clk(usr_clk),.payload(payload));
BSCANE2 #(.JTAG_CHAIN(2)) tap(.CAPTURE(cap),.SHIFT(shift),.SEL(sel),.TDO(tdo));
mcpu_x4_snapshot snapshot(.sys_clk(sys_clk),.jtag_clk(jtag_clk),.payload(payload),.sel(sel),.capture(cap),.shift(shift),.tdo(tdo));
endmodule
