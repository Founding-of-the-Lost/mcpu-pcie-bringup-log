# V10 retained-image frequency result ? 2026-11-03

Windows boot2026-11-03 02:40:49(host display). Read current v10 without programming.12valid512-bit packets, zero invalid; system heartbeat advances and accumulated records remain stable. No Windows VEN10EE endpoint.

4650 nominal1ms input windows classify approximately100MHz relative to nominal50MHz board clock; zero input125MHz windows. Input peak99817counts/window.4650 PIPE windows classify approximately125MHz, peak124771. Peak-count ratio1.2499975.4652 nonzero reference windows include partial beginning/end intervals; lastnonzero13737/17347counts are partial, NOT steady13.7/17.3MHz clocks.

MMCM accumulated232528460syscycles=4.6505692nominalseconds, exactly1sampled lock rise and1fall. Firstlock864138ms; firstloss868789ms; last reference-progress868789ms. This supports sustained sampled lock while input/PIPE had expected rates, then progress loss and MMCMunlock in the same1ms bucket. It does not establish causality or analog edge timing. CPLL remains high; TXPD00, userready and both resetdone high. RXidle never sampled low; link never sampled up. LTSSM08,previous04.

These results do not support speculative MMCM divider/bandwidth changes or attributing failure to backend processing. Unresolved paths include receive detection/clocking, documented lane wiring and host/board behavior. Internal monitor does not prove motherboard clock gating. Receiver-only clones on other published lanes were considered, but activate extra terminations and need separate native-init qualification. First investigate the existing native divided/generated OOB clock feeding CLKRSVD0, which was NOT measured by the PIPE counter. This is a smaller observation change.

No programming, host reset, BIOS/driver change or SPI flash write during these reads. Full raw evidence and limits preserved.
