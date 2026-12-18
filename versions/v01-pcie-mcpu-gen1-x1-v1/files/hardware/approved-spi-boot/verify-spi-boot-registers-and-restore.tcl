# Boot verification is gated on successful independent full flash readback.
set root [file dirname [file normalize [info script]]]
if {![file exists [file join $root VERIFY-AFTER.json]]} {error "No independently verified flash image"}
set restore [file join $root restore-c11.bit]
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
refresh_hw_device -update_hw_probes false $dev
foreach {name expected} {REGISTER.CONFIG_STATUS.BIT08_MODE_PIN_M[0] 1 REGISTER.CONFIG_STATUS.BIT09_MODE_PIN_M[1] 0 REGISTER.CONFIG_STATUS.BIT10_MODE_PIN_M[2] 0} {
 if {[get_property $name $dev] != $expected} {error "Master SPI mode pins changed"}
}
set result [catch {
 set start [clock milliseconds]
 set done [boot_hw_device -timeout 120 $dev]
 puts "SPI_BOOT_TOOL_RETURN=$done"
 puts "SPI_BOOT_COMMAND_ELAPSED_MS=[expr {[clock milliseconds]-$start}]"
 # Vivado2025.2 may return empty even when boot reports DONE HIGH.
 # status_check reads actual internal/pin DONE and CRC registers below.
 status_check $dev SPI_BOOT
 foreach name [list_property $dev] {
  if {[string match REGISTER.BOOT_STATUS* $name]} {puts "SPI_BOOT.$name=[get_property $name $dev]"}
 }
 foreach name {REGISTER.BOOT_STATUS.BIT01_0_FALLBACK REGISTER.BOOT_STATUS.BIT04_0_ID_ERROR REGISTER.BOOT_STATUS.BIT05_0_CRC_ERROR REGISTER.BOOT_STATUS.BIT06_0_WRAP_ERROR} {
  if {[get_property $name $dev] != 0} {error "SPI boot error $name"}
 }
 puts "GEN1_SPI_BOOT_ACCEPTED"
} message]
set restore_result [catch {
 set_property PROGRAM.FILE $restore $dev
 set_property PROBES.FILE {} $dev
 program_hw_devices $dev
 status_check $dev C11_AFTER_SPI_BOOT
 puts "C11_RESTORED_AFTER_SPI_BOOT_TEST"
} restore_message]
puts "SPI_BOOT_RESULT=$result"
puts "SPI_BOOT_MESSAGE=$message"
puts "RESTORE_RESULT=$restore_result"
puts "RESTORE_MESSAGE=$restore_message"
close_hw_target
close_hw_manager
if {$restore_result} {error "C11 restoration failed: $restore_message"}
if {$result} {error "SPI boot failed: $message"}
puts "GEN1_SPI_BOOT_AND_RESTORE_PASS"
