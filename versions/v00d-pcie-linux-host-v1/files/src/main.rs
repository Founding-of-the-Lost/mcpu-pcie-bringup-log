#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
fn main() {
    if let Err(e) = run() {
        eprintln!("{e}");
        std::process::exit(1);
    }
}
#[cfg(not(all(target_os = "linux", target_arch = "x86_64")))]
fn main() {
    eprintln!(
        "This backend requires native Linux x86_64; WSL cannot map a Windows-owned PCIe card."
    );
    std::process::exit(1);
}
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
fn run() -> Result<(), Box<dyn std::error::Error>> {
    use mcpu_pcie_control::RegisterIo;
    const USAGE: &str = "usage: mcpu-linux-bar 0000:01:00.0 [--enable-device] [--echo | --query]";
    let mut args = std::env::args().skip(1);
    let bdf = args.next().ok_or(USAGE)?;
    if bdf == "--help" || bdf == "-h" {
        println!("{USAGE}\nNative Linux x86_64 only. Default: read registers; --echo writes PCD1 diagnostic commands; --query writes an MCP1 query.");
        return Ok(());
    }
    let mut enable = false;
    let mut echo = false;
    let mut query = false;
    for arg in args {
        match arg.as_str() {
            "--enable-device" => enable = true,
            "--echo" => echo = true,
            "--query" => query = true,
            _ => return Err("unknown option".into()),
        }
    }
    if echo && query {
        return Err("choose either --echo or --query".into());
    }
    let mut bar = mcpu_linux_bar::LinuxBar::open(&bdf, echo || query, enable)?;
    let identity = bar.identity();
    let state = bar.read32(8)?;
    let sequence = bar.read32(0x0c)?;
    println!(
        "{} ABI1 state=0x{state:08x} sequence={sequence}",
        if identity == 0x3144_4350 {
            "PCD1 diagnostic"
        } else {
            "MCP1 MCPU"
        }
    );
    let (speed, width) = bar.link_info();
    println!("link_speed={speed:?} link_width={width:?}");
    if echo {
        let payload = std::array::from_fn(|i| i as u8);
        let count = mcpu_linux_bar::diagnostic_echo(
            &mut bar,
            sequence.wrapping_add(1),
            0xa5,
            payload,
            20000,
        )?;
        println!("DIAGNOSTIC_ECHO_PASS accepted_counter={count}");
    } else if query {
        let mut host = mcpu_pcie_control::Mailbox::connect(bar).map_err(|e| format!("{e:?}"))?;
        // C11 opcode0 returns the current snapshot and does not run/reset the fabric.
        host.start(
            sequence.wrapping_add(1),
            mcpu_pcie_control::Command {
                op: 0,
                flags: 0,
                args: [0; 16],
            },
        )
        .map_err(|e| format!("{e:?}"))?;
        let reply = host
            .complete(sequence.wrapping_add(1), 20000)
            .map_err(|e| format!("{e:?}"))?;
        if reply.status != 0 {
            return Err(format!("engine rejected query: {}", reply.status).into());
        }
        println!(
            "MCPU_QUERY_PASS sequence={} snapshot_bytes={}",
            reply.sequence,
            reply.snapshot.len()
        );
    }
    Ok(())
}
