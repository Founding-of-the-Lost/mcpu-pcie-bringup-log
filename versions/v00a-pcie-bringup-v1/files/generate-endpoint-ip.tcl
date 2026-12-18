set root [file dirname [info script]]
create_project mcpu_endpoint_ip [file join $root endpoint-ipgen] -part xc7k325tffg676-2
source [file join $root endpoint-generated pcie-s7-generate-only.tcl]
report_ip_status -file [file join $root endpoint-ip-status.txt]
puts "ENDPOINT_PCIE_IP_GENERATION_COMPLETE"
exit