set root [file dirname [file normalize [info script]]]
write_cfgmem -force -format mcs -size 32 -interface SPIx4 -loadbit "up 0x00000000 [file join $root c11-v34-fast.bit]" -file [file join $root c11-v34-fast.mcs]
puts "MCS_DONE"
