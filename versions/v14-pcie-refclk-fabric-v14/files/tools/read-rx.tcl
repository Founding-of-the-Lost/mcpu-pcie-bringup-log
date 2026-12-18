puts "STATUS_LAYOUT=USER4_RX512_V13"
connect -url tcp:localhost:3121
set matches [jtag targets -target-properties -filter {level == 1 && name == "xc7k325t" && jtag_cable_serial == "<JTAG-SERIAL>"}]
if {[llength $matches] != 1} {error "Expected exact reviewed JTAG device"}
set props [lindex $matches 0]
if {[dict get $props irlen] != 6} {error "Unexpected instruction length"}
jtag targets -set -filter {level == 1 && name == "xc7k325t" && jtag_cable_serial == "<JTAG-SERIAL>"}
puts "STATUS_TARGET=$props"
jtag frequency 3000000
puts "STATUS_JTAG_HZ=[jtag frequency]"
set seq [jtag sequence]
$seq state RESET
$seq irshift -state IDLE -integer 6 35
$seq run
$seq clear
# Prime the previous-snapshot handshake; zero is not a diagnostic record.
$seq irshift -state IDLE -integer 6 35
$seq drshift -state IDLE -capture -tdi 0 512
$seq run
$seq clear
after 50
for {set i 0} {$i < 12} {incr i} {
 $seq clear
 $seq irshift -state IDLE -integer 6 35
 $seq drshift -state IDLE -capture -tdi 0 512
 set value [$seq run -integer -single]
 puts "STATUS_WORD=$value"
 after 50
}
$seq clear
$seq irshift -state IDLE -integer 6 63
$seq run
$seq delete
disconnect
exit
