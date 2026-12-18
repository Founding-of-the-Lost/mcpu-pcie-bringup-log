# Experimental native Linux PCIe control client

Requires native Linux x86_64, an unbound MCPU/diagnostic endpoint and permission to map its 4 KiB BAR0. This is not a Windows driver. WSL was used for synthetic tests and cannot map the card owned by the Windows host.

The supplied artifacts/mcpu-linux-bar-linux-x86_64 is a statically linked Linux executable. Identify the actual PCI address with lspci. Examples (substitute the actual address):

```
sudo ./mcpu-linux-bar-linux-x86_64 0000:01:00.0 --enable-device
sudo ./mcpu-linux-bar-linux-x86_64 0000:01:00.0 --enable-device --echo
sudo ./mcpu-linux-bar-linux-x86_64 0000:01:00.0 --enable-device --query
```

Default mode reads identity/status. --echo submits and verifies one PCD1 diagnostic transaction, then acknowledges it. --query uses the existing MCP1 client and C11 query opcode0; it does not run or reset the fabric. Choose the command matching the loaded image. Existing pending/busy work is preserved; a timeout never resubmits. These are control tests, not performance benchmarks.

--enable-device explicitly takes one kernel PCI enable reference and releases that reference while the exclusive resource lock is still held. Returning the enable count does not guarantee reversal of every kernel initialization side effect. Without that option the device must already be enabled; the client borrows that state. No bus-master/DMA enabling is performed.

The adapter validates vendor/device/class, BAR geometry, absence of a bound driver, mailbox identity and ABI. It uses aligned volatile 32-bit accesses, fences, and an advisory exclusive flock. Cooperating-client locking does not prevent a kernel driver from binding. Keep the device unbound and powered; close the application before reconfiguring or removing the FPGA. Native resource mmap/locking remains to be validated on the physical endpoint.

Validation: 11 native Linux tests against synthetic resource files, including bounds, read-only access, ownership, enable-reference cleanup, timeout/no-resubmit behavior and fault rejection. Echo bytes come from the actual diagnostic RTL in Icarus, with provenance in fixtures/. Strict Clippy passes for all Linux targets. No physical PCIe BAR exchange has been performed.

Native Linux build: cargo build --release (local dependency ../pcie-bringup-v1/host, no registry dependencies). This session cross-built using Rust1.78, the Linux musl target and rust-lld, then executed tests in WSL. The Linux target component was added to the existing Windows Rust toolchain; no Windows kernel driver or security-setting change was installed.

Kernel interface reference: https://www.kernel.org/doc/html/latest/PCI/sysfs-pci.html
