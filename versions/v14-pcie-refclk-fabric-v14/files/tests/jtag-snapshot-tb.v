`timescale 1ns/1ps
module jtag_snapshot_tb;
reg sys_clk=0,jtag_clk=0,sel=1,capture=0,shift=0;
always #10 sys_clk=~sys_clk;always #70 jtag_clk=~jtag_clk;
reg[511:0]payload=512'h123456789abcdef0;wire tdo;
mcpu_rx_jtag_snapshot dut(.sys_clk(sys_clk),.jtag_clk(jtag_clk),.payload(payload),
 .sel(sel),.capture(capture),.shift(shift),.tdo(tdo));
reg[511:0]got,expected;integer i;
task scan;begin
 @(negedge jtag_clk);capture=1;shift=0;
 @(negedge jtag_clk);capture=0;shift=1;
 for(i=0;i<512;i=i+1)begin got[i]=tdo;@(posedge jtag_clk);@(negedge jtag_clk);end
 shift=0;
end endtask
initial begin
 scan;if(got!==512'b0)$fatal(1,"first scan must be discarded zero snapshot");
 expected=payload;scan;if(got!==expected)$fatal(1,"second scan wrong previous snapshot");
 // Request at second capture already sampled old payload; change source during
 // later shifting and verify coherent previous acquisition, not a live bus.
 payload=~expected;scan;if(got!==expected)$fatal(1,"third scan not stable old acquisition");
 scan;if(got!==~expected)$fatal(1,"fourth scan wrong updated payload");
 sel=0;capture=1;repeat(4)@(posedge jtag_clk);#1;
 if(dut.request!==dut.ack)$fatal(1,"deselected capture changed handshake");
 $display("PASS: USER4 previous-snapshot pipeline,512bit LSB scan,selection");$finish;
end
initial begin #1000000;$fatal(1,"timeout");end
endmodule
