open_hw_manager
connect_hw_server -url localhost:3121
set targets [get_hw_targets -quiet *Digilent/<JTAG-SERIAL>]
if {[llength $targets] != 1} {error "Expected exactly the reviewed Digilent target"}
current_hw_target [lindex $targets 0]
open_hw_target
set devices [get_hw_devices -quiet xc7k325t_0]
if {[llength $devices] != 1} {error "Expected exactly XC7K325T"}
set dev [lindex $devices 0]
refresh_hw_device -update_hw_probes false $dev
puts "PREFLIGHT_DEVICE=$dev"
foreach name [list_property $dev] {
 if {[regexp {REGISTER\.(CONFIG_STATUS|BOOT_STATUS)|PART$} $name]} {puts "$name=[get_property $name $dev]"}
}
foreach mon [get_hw_sysmons -quiet -of_objects $dev] {
 refresh_hw_sysmon $mon
 foreach name [list_property $mon] {
  if {[regexp {^(TEMPERATURE|VCCINT|VCCAUX|VCCBRAM)$} $name]} {puts "SYSMON.$name=[get_property $name $mon]"}
 }
}
puts "GEN1_READONLY_HARDWARE_PREFLIGHT_COMPLETE_NO_PROGRAMMING"
close_hw_target
close_hw_manager
