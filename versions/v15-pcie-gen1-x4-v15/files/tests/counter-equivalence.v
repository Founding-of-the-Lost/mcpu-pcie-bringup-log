module counter_equivalence(input[31:0]pipe_cycles);
wire carry8=&pipe_cycles[7:0],carry16=&pipe_cycles[15:0],carry24=&pipe_cycles[23:0];
wire[31:0]pipe_next={(pipe_cycles[31:24]+{7'b0,carry24}),(pipe_cycles[23:16]+{7'b0,carry16}),(pipe_cycles[15:8]+{7'b0,carry8}),(pipe_cycles[7:0]+8'd1)};
always @* begin
 assert(pipe_next==pipe_cycles+32'd1);
 assert((pipe_cycles[7:0]==8'hfe)==(&pipe_next[7:0]));
 assert((pipe_cycles[15:0]==16'hfffe)==(&pipe_next[15:0]));
 assert((pipe_cycles[23:0]==24'hfffffe)==(&pipe_next[23:0]));
end
endmodule
