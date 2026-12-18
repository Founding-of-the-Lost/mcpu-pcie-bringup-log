`timescale 1ns/1ps
module tb;
reg sys=0,tx=0,user=0,run_tx=1;
always #10 sys=~sys;
always #5 if(run_tx)tx=~tx;
always #4 user=~user;
reg[15:0]flags=0;wire[511:0]p;
mcpu_frequency_core #(.TICK_CYCLES(50),.REF100_MIN(98),.REF100_MAX(102),.REF125_MIN(123),.REF125_MAX(127)) dut(sys,tx,user,flags,6'd0,p);
reg[31:0]saved_high,saved_loss;reg[23:0]prior_count,next_count,delta;reg[15:0]prior_bins;integer i;reg wrapped=0;
task check(input ok,input[255:0]msg);begin if(!ok)begin $display("FAIL %s at %t",msg,$time);$fatal;end end endtask
task step;begin @(posedge sys);#1;end endtask
task tick;reg[31:0]old_ms;integer guard;begin
 old_ms=dut.prior_ms;guard=0;
 while(dut.prior_ms==old_ms&&guard<60)begin step;guard=guard+1;end
 check(guard<60,"millisecond measurement tick");
end endtask
initial begin
 repeat(10)step;
 check(dut.mmcm_high_cycles==0,"initial lock-high count zero");
 // Raw flag traverses flags0,flags1, then the frequency accumulator samples it.
 // A six-cycle raw high must contribute exactly six accumulated sys-clock cycles.
 @(negedge sys);flags[1]=1;
 step;check(dut.mmcm_high_cycles==0,"first synchronizer clock not counted");
 step;check(dut.mmcm_high_cycles==0,"second synchronizer clock not counted early");
 step;check(dut.mmcm_high_cycles==1,"third clock starts accumulation");
 repeat(3)step;check(dut.mmcm_high_cycles==4,"four observed high cycles");
 @(negedge sys);flags[1]=0;
 step;check(dut.mmcm_high_cycles==5,"fall propagates through stage one");
 step;check(dut.mmcm_high_cycles==6,"fall propagates through stage two");
 step;check(dut.mmcm_high_cycles==6,"no extra high-cycle tail");
 check(dut.lock_rises==1&&dut.lock_falls==1,"exact first pulse edge counts");
 saved_loss=dut.first_loss_ms;repeat(4)step;check(dut.mmcm_high_cycles==6,"stable-low accumulator holds");
 // Exercise carry across multiple byte slices and terminal saturation.
 @(negedge sys);flags[1]=1;repeat(4)step;
 @(negedge sys);dut.mmcm_high_cycles=32'h0000fffe;
 step;check(dut.mmcm_high_cycles==32'h0000ffff,"high-cycle low byte reaches max");
 step;check(dut.mmcm_high_cycles==32'h00010000,"high-cycle multi-byte carry");
 @(negedge sys);dut.mmcm_high_cycles=32'hfffffffe;
 step;check(dut.mmcm_high_cycles==32'hffffffff,"high-cycle reaches saturation");
 repeat(4)step;check(dut.mmcm_high_cycles==32'hffffffff,"high-cycle does not wrap");
 // Both edge counters must saturate independently while real synchronized edges continue.
 @(negedge sys);flags[1]=0;repeat(4)step;
 @(negedge sys);dut.lock_rises=16'hfffe;dut.lock_falls=16'hfffe;
 flags[1]=1;repeat(4)step;check(dut.lock_rises==16'hffff,"rise count reaches saturation");
 @(negedge sys);flags[1]=0;repeat(4)step;check(dut.lock_falls==16'hffff,"fall count reaches saturation");
 @(negedge sys);flags[1]=1;repeat(4)step;
 @(negedge sys);flags[1]=0;repeat(4)step;
 check(dut.lock_rises==16'hffff&&dut.lock_falls==16'hffff,"edge counts never wrap");
 check(dut.first_loss_ms==saved_loss,"first loss survives later edges and saturation");
 // Put a stopped source near rollover, settle its registered Gray synchronizers,
 // then run normally. Discard the one artificial jump/start window, and require
 // every subsequent full window (including the real wrap) to add exactly one bin.
 run_tx=0;repeat(5)step;
 @(negedge sys);dut.history.tx_count=24'hffff00;dut.history.tx_gray=(24'hffff00>>1)^24'hffff00;
 repeat(5)step;@(negedge sys);run_tx=1;
 tick; // Initial setup/jump/partial interval deliberately excluded.
 for(i=0;i<5;i=i+1)begin
  prior_count=dut.ref_prior;prior_bins=dut.ref_100_windows;
  tick;next_count=dut.ref_prior;delta=next_count-prior_count;
  check(delta>=98&&delta<=102,"full 100MHz window through modulo boundary");
  check(dut.ref_100_windows==prior_bins+1'b1,"one new bin per full window");
  if(next_count<prior_count)wrapped=1;
 end
 check(wrapped,"natural sampled rollover observed");
 @(negedge sys);dut.ref_100_windows=16'hfffe;
 tick;check(dut.ref_100_windows==16'hffff,"frequency bin reaches saturation");
 tick;check(dut.ref_100_windows==16'hffff,"frequency bin never wraps");
 $display("PASS boundaries: exact six-cycle lock pulse and synchronization latency, byte carry, 32-bit high-time saturation, 16-bit edge saturation, persistent first-loss, natural modulo delta/bin increment, window saturation");$finish;
end
initial begin #100000;$display("FAIL watchdog");$fatal;end
endmodule
