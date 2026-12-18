set here [file dirname [file normalize [info script]]]
write_cfgmem -format bin -interface SPIx1 -size 32 -loadbit "up 0x00000000 [file join $here pcie-diagnostic-x1.bit]" [file join $here pcie-diagnostic-x1-spi1.bin]
write_cfgmem -format mcs -interface SPIx1 -size 32 -loadbit "up 0x00000000 [file join $here pcie-diagnostic-x1.bit]" [file join $here pcie-diagnostic-x1-spi1.mcs]
puts "OFFLINE_FLASH_FILES_CREATED_NO_HARDWARE_ACCESS"
