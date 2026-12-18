# Corrected minimal-link warm restart ? 2026-11-03

Windows boot11/3/2026 02:02:58. Twelve valid retained-v9b packets show first MMCM/CPLL lock1430143ms; last observed TXOUT progress1434784ms,4641ms later. NowCPLL1/MMCM0, TXPD00, TXuserrdy1, both resetdone1; RXidle never sampled0, link never sampledup, LTSSM08 (previous06), no Windows endpoint. This matches full-v8's4612ms interval qualitatively; intervals do not prove continuous input delivery/lock. Backend removal did not produce a working link. Root cause remains shared PHY/board/host or its implementation.

Read-only source review confirms PERST-sensitive reset FSM did assert GT reset after restart. User_reset staying high is expected until PHY link; it is not independent reset-failure proof. Official local AMD mmcm_pll_drp_func_7s_mmcm.vh tables at feedback10 match encoded lock0xe73e8fa401/filter0x3d4. No concrete filter/bandwidth fault found. Published working GTX implementation shares OPTIMIZED,jitter0.010,nominal10ns and10/8 configuration.

Read-only Windows topology found no evidence of SSD lane sharing disabling the slot and cannot reliably map the installed card to a specific rootport. MSI manual PDFpage30 lists E1CPU5x16,E2chipset3x1,E3chipset4x4,E4chipset3x1: https://download.msi.com/archive/mnu_exe/mb/PROZ790-AMAXWIFI_EN.pdf . RP01 empty cannot be assumed to be FPGA slot; no port reset/rescan was attempted.

A timestamped JTAG read conditionally aligns first lock~08:02:39.756UTC and last progress~08:02:44.397UTC against Windows boot08:02:58.500UTC. Offset spread3ms across samples. This suggests activity ended during pre-OS initialization, but assumes continuous nominal50MHz board time and does not reconstruct host UTC corrections; not proof of firmware clock gating. HOST-TIME-ANCHOR.json records limits.

Next measurement must distinguish approximately100 vs125MHz input windows and record accumulated MMCMlock time/losses, because ever-lock flags alone leave these unknown. No new reset or MMCM configuration change justified by this review. Current v9b evidence saved before any new observation image; flash unchanged.
