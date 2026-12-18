task write32(input [11:0] address,input [31:0] data,input [3:0] strobe,input integer skew,input [1:0] expected_resp);
 reg [1:0] held;integer k;begin
 @(negedge clk);
 if(skew>=0)begin
  awaddr=address;awvalid=1;do @(posedge clk);while(!awready);@(negedge clk);awvalid=0;wdata=32'hxxxxxxxx;wstrb=4'hx;
  repeat(skew)@(negedge clk);
  wdata=data;wstrb=strobe;wvalid=1;do @(posedge clk);while(!wready);@(negedge clk);wvalid=0;wdata=32'hxxxxxxxx;wstrb=4'hx;
 end else begin
  wdata=data;wstrb=strobe;wvalid=1;do @(posedge clk);while(!wready);@(negedge clk);wvalid=0;wdata=32'hxxxxxxxx;wstrb=4'hx;
  repeat(-skew)@(negedge clk);
  awaddr=address;awvalid=1;do @(posedge clk);while(!awready);@(negedge clk);awvalid=0;wdata=32'hxxxxxxxx;wstrb=4'hx;
 end
 wait(bvalid);held=bresp;if(held!==expected_resp)$fatal(1,"write response addr=%h got=%d expected=%d",address,held,expected_resp);
 repeat(3)begin @(negedge clk);if(!bvalid||bresp!==held)$fatal(1,"B response changed under backpressure");end
 bready=1;@(negedge clk);bready=0;
 end endtask
 task read32(input [11:0] address,output [31:0] data,input [1:0] expected_resp);
 reg [31:0] held;reg [1:0] hr;begin
 @(negedge clk);araddr=address;arvalid=1;do @(posedge clk);while(!arready);@(negedge clk);arvalid=0;
 wait(rvalid);held=rdata;hr=rresp;if(hr!==expected_resp)$fatal(1,"read response addr=%h",address);
 repeat(2)begin @(negedge clk);if(!rvalid||rdata!==held||rresp!==hr)$fatal(1,"R response changed under backpressure");end
 data=held;rready=1;@(negedge clk);rready=0;
 end endtask
