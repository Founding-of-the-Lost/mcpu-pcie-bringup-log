set root [file dirname [file normalize [info script]]]
proc status_check {dev label} {
 refresh_hw_device -update_hw_probes false $dev
 foreach {name expected} {REGISTER.CONFIG_STATUS.BIT00_CRC_ERROR 0 REGISTER.CONFIG_STATUS.BIT13_DONE_INTERNAL_SIGNAL_STATUS 1 REGISTER.CONFIG_STATUS.BIT14_DONE_PIN 1 REGISTER.CONFIG_STATUS.BIT15_IDCODE_ERROR 0 REGISTER.CONFIG_STATUS.BIT17_SYSTEM_MONITOR_OVER-TEMP_ALARM_STATUS 0} {
  set value [get_property $name $dev]; puts "$label.$name=$value"
  if {$value != $expected} {error "$label failed $name"}
 }
 foreach mon [get_hw_sysmons -quiet -of_objects $dev] {
  refresh_hw_sysmon $mon
  foreach name {TEMPERATURE VCCINT VCCAUX VCCBRAM} {puts "$label.SYSMON.$name=[get_property $name $mon]"}
  if {[get_property TEMPERATURE $mon] > 70.0} {error "Bench temperature guard"}
  if {[get_property VCCINT $mon] < 0.95 || [get_property VCCINT $mon] > 1.05} {error "Core voltage guard"}
 }
}
open_hw_manager
connect_hw_server -url localhost:3121
set targets [get_hw_targets -quiet *Digilent/<JTAG-SERIAL>]
if {[llength $targets] != 1} {error "Expected reviewed target"}
current_hw_target [lindex $targets 0]
open_hw_target
set devices [get_hw_devices -quiet xc7k325t_0]
if {[llength $devices] != 1} {error "Expected XC7K325T"}
set dev [lindex $devices 0]
status_check $dev BEFORE
set result [catch {
 set_property PROBES.FILE {} $dev
 set_property PROGRAM.FILE [file join $root candidate.bit] $dev
 program_hw_devices $dev
 status_check $dev RX_KNOWN50_CONTROL_V13_CANDIDATE
 puts "RX_KNOWN50_CONTROL_V13_VOLATILE_LOAD_PASS_FLASH_UNCHANGED"
} message]
if {$result} {
 puts "CANDIDATE_FAILED=$message"
 set_property PROGRAM.FILE [file join $root rollback-deployed.bit] $dev
 program_hw_devices $dev
 status_check $dev DEPLOYED_ROLLBACK
 puts "DEPLOYED_VOLATILE_ROLLBACK_PASS"
}
close_hw_target
close_hw_manager
if {$result} {error $message}






