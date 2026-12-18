set root [file dirname [info script]]
open_project [file join $root ipbuild mcpu_pcie.xpr]
set core [get_ips mcpu_pcie_gen2x4]
create_ip_run $core
set run [get_runs mcpu_pcie_gen2x4_synth_1]
launch_runs $run -jobs 4
wait_on_run $run
set status [get_property STATUS $run]
puts "PCIE_PROJECT_RUN_STATUS=$status"
if {![string match {*Complete*} $status]} {error "PCIe OOC synthesis did not complete"}
set dcp [file join [get_property DIRECTORY $run] mcpu_pcie_gen2x4.dcp]
if {![file exists $dcp]} {error "Missing completed PCIe synthesis checkpoint"}
puts "PCIE_VERIFIED_OOC_SYNTHESIS_PASS"
exit