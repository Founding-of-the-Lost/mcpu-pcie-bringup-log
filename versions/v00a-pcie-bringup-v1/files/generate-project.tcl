set root [file dirname [info script]]
create_project mcpu_pcie [file join $root ipbuild] -part xc7k325tffg676-2
create_ip -name pcie_7x -vendor xilinx.com -library ip -version 3.3 -module_name mcpu_pcie_gen2x4
set core [get_ips mcpu_pcie_gen2x4]
set_property -dict [list CONFIG.Maximum_Link_Width {X4} CONFIG.Link_Speed {5.0_GT/s} CONFIG.Ref_Clk_Freq {100_MHz} CONFIG.Bar0_Size {4} CONFIG.Bar0_Scale {Kilobytes}] $core
generate_target all $core
report_ip_status -file [file join $root ip-status.txt]
puts "PCIE_GEN2_X4_OUTPUTS_GENERATED"
if {[catch {synth_ip $core} result]} {
 puts "PCIE_OOC_SYNTHESIS_UNAVAILABLE=$result"
 exit 2
}
puts "PCIE_OOC_SYNTHESIS_PASS"
exit