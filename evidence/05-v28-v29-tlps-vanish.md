# v28/v29 (2026-11-15): link at L0, packets on the wire, nothing reaches the core

v28 watches the PCIE_2_1 transaction interface; v29 adds K-symbol detectors on the PIPE bus. After a host restart
the core never asks for a config completion (TRNTCFGREQ) and never presents a received TLP (TRNRSRCRDY), and no error bit
is set. v29 shows start-of-TLP (STP) and END symbols arriving on RX. So TLPs reached the hard block and were silently lost.
Cause (found in v29): the eight PCIe buffer RAMB36E1 had DOB_REG=1 but REGCLKB unconnected.

## v28 after host restart, last frame (ever_high per signal)
Source: `pcie-c11-gen1-x1-v28/a28x.json` (trimmed)

```
system_ms=556992 phy_link_up=True
  TRNRDSTRDY(in)               ever_high=1
  TRNRSRCRDY                   ever_high=0
  TRNRSOF                      ever_high=0
  TRNTCFGREQ                   ever_high=0
  TRNTCFGGNT(in)               ever_high=0
  TRNTSRCRDY(in)               ever_high=0
  TRNTDSTRDY[0]                ever_high=1
  TRNLNKUP                     ever_high=1
  CFGCOMMAND_IO_EN             ever_high=0
  CFGCOMMAND_MEM_EN            ever_high=0
  CFGCOMMAND_BUS_MASTER        ever_high=0
  CFGMSGRECEIVED               ever_high=0
  PLRECEIVEDHOTRST             ever_high=0
  TRNTERRDROP                  ever_high=0
  CFGDEVSTATUS_CORR_ERR        ever_high=0
  CFGDEVSTATUS_UR_DETECTED     ever_high=0
  CFGDEVSTATUS_NONFATAL        ever_high=0
  CFGDEVSTATUS_FATAL           ever_high=0
  CFGMSG_SET_SLOT_POWER        ever_high=0
  CFGCOMMAND_INTX_DISABLE      ever_high=0
  CFGCOMMAND_SERR_EN           ever_high=0
  CFGPCIELINKSTATE[0]          ever_high=0
  CFGPCIELINKSTATE[1]          ever_high=0
  CFGPCIELINKSTATE[2]          ever_high=0
```

## v29 baseline, last frame
Source: `pcie-c11-gen1-x1-v29/b29x.json` (trimmed)

```
system_ms=16766 phy_link_up=True
  RX_STP_lo                    ever_high=1
  RX_STP_hi                    ever_high=0
  RX_SDP_lo                    ever_high=1
  RX_SDP_hi                    ever_high=1
  RX_END_lo                    ever_high=1
  RX_END_hi                    ever_high=1
  TRNTCFGREQ                   ever_high=0
  TRNRSRCRDY                   ever_high=0
  TX_STP_lo                    ever_high=0
  TX_STP_hi                    ever_high=0
  TX_SDP_lo                    ever_high=1
  TX_SDP_hi                    ever_high=0
  TX_END_lo                    ever_high=0
  TX_END_hi                    ever_high=1
  TRNTSRCRDY(in)               ever_high=0
  TRNLNKUP                     ever_high=1
  CFGDEVSTATUS_CORR_ERR        ever_high=0
  CFGDEVSTATUS_UR_DETECTED     ever_high=0
  CFGDEVSTATUS_NONFATAL        ever_high=0
  CFGDEVSTATUS_FATAL           ever_high=0
  CFGCOMMAND_MEM_EN            ever_high=0
  CFGMSGRECEIVED               ever_high=0
  TRNRDSTRDY(in)               ever_high=1
  TRNTERRDROP                  ever_high=0
```

## v30 (REGCLKB connected) baseline: CFGMSGRECEIVED goes high
Source: `pcie-c11-gen1-x1-v30/b30x.json` (trimmed)

```
system_ms=21181 phy_link_up=True
  RX_STP_lo                    ever_high=0
  RX_STP_hi                    ever_high=1
  RX_SDP_lo                    ever_high=1
  RX_SDP_hi                    ever_high=1
  RX_END_lo                    ever_high=1
  RX_END_hi                    ever_high=1
  TRNTCFGREQ                   ever_high=0
  TRNRSRCRDY                   ever_high=0
  TX_STP_lo                    ever_high=0
  TX_STP_hi                    ever_high=0
  TX_SDP_lo                    ever_high=1
  TX_SDP_hi                    ever_high=0
  TX_END_lo                    ever_high=0
  TX_END_hi                    ever_high=1
  TRNTSRCRDY(in)               ever_high=0
  TRNLNKUP                     ever_high=1
  CFGDEVSTATUS_CORR_ERR        ever_high=0
  CFGDEVSTATUS_UR_DETECTED     ever_high=0
  CFGDEVSTATUS_NONFATAL        ever_high=0
  CFGDEVSTATUS_FATAL           ever_high=0
  CFGCOMMAND_MEM_EN            ever_high=0
  CFGMSGRECEIVED               ever_high=1
  TRNRDSTRDY(in)               ever_high=1
  TRNTERRDROP                  ever_high=0
```
