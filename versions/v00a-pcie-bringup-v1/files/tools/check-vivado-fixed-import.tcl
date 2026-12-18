set here [file dirname [file normalize [info script]]]
create_project -in_memory -part xc7k325tffg676-2
read_edif [file join $here vivado-fixed mcpu_pcie_endpoint.edf]
link_design -top mcpu_pcie_endpoint -part xc7k325tffg676-2
read_xdc [file join $here board-family-reference-placement.xdc]
create_clock -name sys50 -period 20.000 [get_ports clk50]
create_clock -name pcie_ref100 -period 10.000 [get_ports pcie_clk_p]
report_drc -file [file join $here endpoint-vivado-fixed-drc.rpt]
write_checkpoint -force [file join $here endpoint-vivado-fixed-import.dcp]
opt_design
write_checkpoint -force [file join $here endpoint-vivado-fixed-opt.dcp]
