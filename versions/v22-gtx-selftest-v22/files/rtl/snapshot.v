module mcpu_x4_snapshot(input sys_clk,input jtag_clk,input[255:0]payload,
 input sel,input capture,input shift,output tdo);
 reg request=0,ack=0;
 (* ASYNC_REG="TRUE" *)reg req0=0,req1=0,ack0=0,ack1=0;
 reg[255:0]snapshot=0,serial=0;
 always @(posedge sys_clk)begin req0<=request;req1<=req0;if(req1!=ack)begin snapshot<=payload;ack<=req1;end end
 always @(posedge jtag_clk)begin
  ack0<=ack;ack1<=ack0;
  if(sel&&capture)begin if(ack1==request)begin serial<=snapshot;request<=~request;end else serial<=0;end
  else if(sel&&shift)serial<={1'b0,serial[255:1]};
 end
 assign tdo=serial[0];
endmodule
