module tb;reg sys_clk=0,user_clk=0;always #10 sys_clk=~sys_clk;always #4 user_clk=~user_clk;
reg mmcm_lock=1,cpll_lock=1,tx_done=1,rx_done=1;wire cpll_reset,gt_reset,user_ready,force_error;wire[255:0]payload;reg prbs_error=0,ref_lost=0,fb_lost=0;reg[1:0]delay_err=0;
selftest_core #(.PHASE_BITS(4),.MS_CYCLES(50))dut(.*);
always @(posedge user_clk)begin delay_err<={delay_err[0],force_error};prbs_error<=delay_err[1];end
initial begin
 #3000000;wait(dut.finished);#200;
 if(payload[31:0]!==32'h4d435042||payload[39:32]!=22||payload[47:40]!=1)$fatal(1,"identity");
 if(payload[127:96]!=16||payload[159:128]!=0||payload[191:160]==0||payload[223:192]!=0)$fatal(1,"clean/injected/settled error discrimination");
 if(!payload[84]||payload[88])$fatal(1,"finish/health");
 $display("SEQUENCER_CLEAN_AND_INJECTED_ERROR_CONTROL_PASS");$finish;end
initial begin #10000000;$fatal(1,"timeout");end
endmodule
