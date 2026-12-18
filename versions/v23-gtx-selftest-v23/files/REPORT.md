# V23 dedicated-reference test ? negative result

The corrected router preserves the actual driven CPLLREFCLKSEL=101 controls. Offline setup, selected physical sites, transmit inhibit, selected serialized GTX fields and 2,812,850 frame words passed. This is not full hold/CDC or analog signoff.

On the physical board, all 12 packets were valid and the system heartbeat advanced. MMCM locked, but CPLL did not; TX/RX reset completion and PRBS counters remained zero. The test did not establish a working lane-0 clock path or PCIe link. Earlier passing quad-1 local-reference controls remain separate evidence.

The rollback-protected runner restored SHA-verified V16. No SPI write or Windows restart occurred. Candidate SHA256: 806915a9b39c8d3ea56961f979074b43fa211dd356cfd6e7f015c7725a1bc0b4.
