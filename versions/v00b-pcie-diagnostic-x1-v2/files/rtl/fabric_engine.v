// PCIe transport diagnostic ONLY. This is not the MCPU and has a distinct PCD1 identity.
module pcie_diagnostic_engine(input wire clk,input wire valid,output wire ready,input wire [7:0] op,input wire [7:0] flags,input wire [127:0] args,output reg done=0,output reg [7:0] status=0,output reg [1263:0] snapshot=0);
reg [31:0] accepted=0;
assign ready=1'b1;
always @(posedge clk) begin
 done<=valid;
 if(valid) begin
  accepted<=accepted+1;
  status<=(op==8'he0)?8'h00:8'h01;
  snapshot<=0;
  snapshot[31:0]<=32'h31444350;
  snapshot[39:32]<=8'h01;
  snapshot[47:40]<=op;
  snapshot[55:48]<=flags;
  snapshot[183:56]<=args;
  snapshot[215:184]<=accepted+1;
 end
end
endmodule
