set root [file dirname [file normalize [info script]]]
set bit [file join $root mcpu-gen1-x1.bit]
write_cfgmem -force -format bin -interface SPIx1 -size 32 -loadbit "up 0x0 $bit" -file [file join $root mcpu-gen1-x1-spi1.bin]
write_cfgmem -force -format mcs -interface SPIx1 -size 32 -loadbit "up 0x0 $bit" -file [file join $root mcpu-gen1-x1-spi1-ihex.mcs]
puts "GEN1_OFFLINE_FLASH_PACKAGING_COMPLETE_NO_HARDWARE_ACCESS"
