# Volatile SRAM load/restore only. No cfgmem object or flash write command.
set root [file dirname [file normalize [info script]]]
set candidate [file join $root candidate.bit]
set restore [file join $root restore-c11.bit]
if {![file exists $candidate] || ![file exists $restore]} {error "Required images missing"}
proc check_status {dev label} {
 refresh_hw_device -update_hw_probes false $dev
 foreach {name expected} {REGISTER.CONFIG_STATUS.BIT00_CRC_ERROR 0 REGISTER.CONFIG_STATUS.BIT13_DONE_INTERNAL_SIGNAL_STATUS 1 REGISTER.CONFIG_STATUS.BIT14_DONE_PIN 1 REGISTER.CONFIG_STATUS.BIT15_IDCODE_ERROR 0 REGISTER.CONFIG_STATUS.BIT16_SECURITY_ERROR 0 REGISTER.CONFIG_STATUS.BIT17_SYSTEM_MONITOR_OVER-TEMP_ALARM_STATUS 0 REGISTER.CONFIG_STATUS.BIT27_HMAC_ERROR 0 REGISTER.CONFIG_STATUS.BIT29_BAD_PACKET_ERROR 0} {
  set value [get_property $name $dev]
  puts "$label.$name=$value"
  if {$value != $expected} {error "$label failed $name"}
 }
 foreach mon [get_hw_sysmons -quiet -of_objects $dev] {
  refresh_hw_sysmon $mon
  foreach name {TEMPERATURE VCCINT VCCAUX VCCBRAM} {puts "$label.SYSMON.$name=[get_property $name $mon]"}
  if {[get_property TEMPERATURE $mon] > 70.0} {error "$label temperature above bench-test guard"}
 }
}
open_hw_manager
connect_hw_server -url localhost:3121
set targets [get_hw_targets -quiet *Digilent/<JTAG-SERIAL>]
if {[llength $targets] != 1} {error "Expected reviewed Digilent target"}
current_hw_target [lindex $targets 0]
open_hw_target
set devices [get_hw_devices -quiet xc7k325t_0]
if {[llength $devices] != 1} {error "Expected XC7K325T"}
set dev [lindex $devices 0]
check_status $dev BEFORE
set result [catch {
 set_property PROBES.FILE {} $dev
 set_property PROGRAM.FILE $candidate $dev
 program_hw_devices $dev
 check_status $dev GEN1_CANDIDATE
 puts "GEN1_VOLATILE_CONFIGURATION_ACCEPTED"
} message]
# Attempt restoration even when candidate programming/status fails.
set restore_result [catch {
 set_property PROGRAM.FILE $restore $dev
 set_property PROBES.FILE {} $dev
 program_hw_devices $dev
 check_status $dev C11_RESTORED
 puts "C11_VOLATILE_RESTORE_ACCEPTED"
} restore_message]
puts "CANDIDATE_RESULT=$result"
puts "CANDIDATE_MESSAGE=$message"
puts "RESTORE_RESULT=$restore_result"
puts "RESTORE_MESSAGE=$restore_message"
close_hw_target
close_hw_manager
if {$restore_result} {error "C11 restoration failed: $restore_message"}
if {$result} {error "Candidate bench test failed: $message"}
puts "GEN1_LOAD_RESTORE_PASS_FLASH_UNTOUCHED"
