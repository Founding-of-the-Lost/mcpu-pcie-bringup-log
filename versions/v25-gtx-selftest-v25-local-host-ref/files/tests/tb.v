module tb;reg sys_clk=0,user_clk=0;reg user_enable=1;reg[159:0]saved_counts;reg[31:0]saved_ms;always #10 sys_clk=~sys_clk;always #4 if(user_enable)user_clk=~user_clk;
reg mmcm_lock=1,cpll_lock=1,tx_done=1,rx_done=1;wire cpll_reset,gt_reset,user_ready,force_error;wire[255:0]payload;reg prbs_error=0;reg[1:0]delay_err=0;
selftest_core #(.PHASE_BITS(4),.MS_CYCLES(50))dut(.*);
always @(posedge user_clk)begin delay_err<={delay_err[0],force_error};prbs_error<=delay_err[1];end
initial begin
 #3000000;wait(dut.finished);#200;
 if(payload[31:0]!==32'h4d435042||payload[39:32]!=25||payload[47:40]!=1)$fatal(1,"identity");
 if(payload[127:96]!=16||payload[159:128]!=0||payload[191:160]==0||payload[223:192]!=0)$fatal(1,"clean/injected/settled error discrimination");
 if(!payload[84]||payload[88])$fatal(1,"finish/health");
 saved_counts=payload[255:96];saved_ms=payload[79:48];user_enable=0;#5000;
 if(payload[255:96]!==saved_counts||payload[79:48]<=saved_ms)$fatal(1,"stopped-user-clock retention/heartbeat");
 $display("STOPPED_USER_CLOCK_RESULTS_RETAINED_SYS_HEARTBEAT_PASS");
 $display("SEQUENCER_CLEAN_AND_INJECTED_ERROR_CONTROL_PASS");$finish;end
initial begin #10000000;$fatal(1,"timeout");end
endmodule
