set root [file dirname [info script]]
create_project -in_memory -part xc7k325tffg676-2
set defs [get_ipdefs -all -filter {NAME == pcie_7x}]
puts "PCIE_IPDEFS=$defs"
create_ip -name pcie_7x -vendor xilinx.com -library ip -version 3.3 -module_name mcpu_pcie_probe -dir [file join $root generated]
report_property [get_ips mcpu_pcie_probe]
puts "PCIE_CATALOG_PROBE_PASS"
exit