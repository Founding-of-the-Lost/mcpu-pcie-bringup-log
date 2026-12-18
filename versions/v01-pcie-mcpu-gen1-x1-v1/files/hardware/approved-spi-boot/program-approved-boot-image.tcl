# Approved persistent boot-image change; exact target and profile guarded.
set root [file dirname [file normalize [info script]]]
set python {C:/Users/<user>/AppData/Local/Programs/Python/Python313/python.exe}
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
if {[llength $targets] != 1} {error "Expected reviewed JTAG target"}
current_hw_target [lindex $targets 0]
open_hw_target
set devices [get_hw_devices -quiet xc7k325t_0]
if {[llength $devices] != 1} {error "Expected XC7K325T"}
set dev [lindex $devices 0]
status_check $dev BEFORE
set parts [get_cfgmem_parts -of_objects $dev -filter {NAME == mx25l25673g-spi-x1_x2_x4}]
if {[llength $parts] != 1} {error "Compatible flash profile missing"}
puts "FLASH_ALIAS=[get_property MEM_DEVICE_ALIAS [lindex $parts 0]]"
set cfg [create_hw_cfgmem -hw_device $dev [lindex $parts 0]]
foreach flag {ERASE BLANK_CHECK CFG_PROGRAM VERIFY} {set_property PROGRAM.$flag 0 $cfg}
set write_started 0
set result [catch {
 create_hw_bitstream -hw_device $dev [get_property PROGRAM.HW_CFGMEM_BITFILE $dev]
 program_hw_devices $dev
 readback_hw_cfgmem -offset 0 -datacount 33554432 -format bin -file [file join $root pre-write-flash.bin] $cfg
 puts [exec $python [file join $root verify-flash.py] before]
 puts "PREWRITE_BACKUP_COMPARISON_PASS"
 set_property PROGRAM.FILES [list [file join $root approved-image.mcs]] $cfg
 set_property PROGRAM.ADDRESS_RANGE use_file $cfg
 set_property PROGRAM.ERASE 1 $cfg
 set_property PROGRAM.BLANK_CHECK 0 $cfg
 set_property PROGRAM.CFG_PROGRAM 1 $cfg
 set_property PROGRAM.VERIFY 1 $cfg
 set write_started 1
 puts "APPROVED_BOOT_FLASH_WRITE_BEGIN"
 program_hw_cfgmem -hw_cfgmem $cfg
 puts "VIVADO_FLASH_PROGRAM_VERIFY_COMPLETE"
 foreach flag {ERASE BLANK_CHECK CFG_PROGRAM VERIFY} {set_property PROGRAM.$flag 0 $cfg}
 readback_hw_cfgmem -offset 0 -datacount 33554432 -format bin -file [file join $root post-write-flash.bin] $cfg
 puts [exec $python [file join $root verify-flash.py] after]
 puts "INDEPENDENT_FULL_FLASH_READBACK_PASS"
} message]
# Always attempt C11 SRAM restoration, even if a flash operation failed.
set restore_result [catch {
 set_property PROGRAM.FILE $restore $dev
 set_property PROBES.FILE {} $dev
 program_hw_devices $dev
 status_check $dev C11_RESTORED
 puts "C11_RESTORED_AFTER_BOOT_FLASH_CHANGE"
} restore_message]
puts "WRITE_STARTED=$write_started"
puts "FLASH_RESULT=$result"
puts "FLASH_MESSAGE=$message"
puts "RESTORE_RESULT=$restore_result"
puts "RESTORE_MESSAGE=$restore_message"
close_hw_target
close_hw_manager
if {$restore_result} {error "C11 restore failed: $restore_message"}
if {$result} {error "Flash operation failed: $message"}
puts "APPROVED_GEN1_BOOT_FLASH_CHANGE_PASS"
