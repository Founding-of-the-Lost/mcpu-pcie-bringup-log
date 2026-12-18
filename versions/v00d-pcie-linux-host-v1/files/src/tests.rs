use super::*;
use std::{
    io::{Read, Seek, SeekFrom},
    sync::atomic::{AtomicU64, Ordering},
};
static NEXT: AtomicU64 = AtomicU64::new(0);
struct Tree {
    root: PathBuf,
    dev: PathBuf,
}
impl Tree {
    fn new(identity: u32) -> Self {
        let root = std::env::temp_dir().join(format!(
            "mcpu-bar-test-{}-{}",
            std::process::id(),
            NEXT.fetch_add(1, Ordering::Relaxed)
        ));
        fs::create_dir(&root).unwrap();
        let dev = root.join("0000:01:00.0");
        fs::create_dir(&dev).unwrap();
        for (n, s) in [
            ("vendor", "0x10ee"),
            ("device", "0x7021"),
            ("class", "0x058000"),
            ("enable", "0"),
            (
                "resource",
                "0000000010000000 0000000010000fff 0000000000000200\n",
            ),
        ] {
            fs::write(dev.join(n), s).unwrap();
        }
        let mut data = vec![0_u8; 4096];
        data[..4].copy_from_slice(&identity.to_le_bytes());
        data[4..8].copy_from_slice(&1_u32.to_le_bytes());
        fs::write(dev.join("resource0"), data).unwrap();
        Self { root, dev }
    }
    fn open(&self, writable: bool, enable: bool) -> Result<LinuxBar, BarError> {
        LinuxBar::open_at(&self.root, "0000:01:00.0", writable, enable)
    }
}
impl Drop for Tree {
    fn drop(&mut self) {
        assert_eq!(self.root.parent(), Some(std::env::temp_dir().as_path()));
        fs::remove_dir_all(&self.root).unwrap();
    }
}
#[test]
fn mapped_words_alignment_bounds_and_enable_cleanup() {
    let t = Tree::new(0x3150434d);
    let mut bar = t.open(true, true).unwrap();
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "1");
    bar.write32(0xffc, 0x12345678).unwrap();
    assert_eq!(bar.read32(0xffc).unwrap(), 0x12345678);
    assert!(bar.read32(3).is_err());
    assert!(bar.write32(4096, 1).is_err());
    assert!(bar.read32(u32::MAX - 3).is_err());
    let mut f = File::open(t.dev.join("resource0")).unwrap();
    f.seek(SeekFrom::Start(4092)).unwrap();
    let mut bytes = [0; 4];
    f.read_exact(&mut bytes).unwrap();
    assert_eq!(bytes, [0x78, 0x56, 0x34, 0x12]);
    drop(bar);
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "0");
}
#[test]
fn readonly_and_existing_enable_reference_are_preserved() {
    let t = Tree::new(0x3150434d);
    fs::write(t.dev.join("enable"), "1").unwrap();
    let mut bar = t.open(false, false).unwrap();
    assert!(bar.write32(0x20, 0xe0).is_err());
    drop(bar);
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "1");
}
#[test]
fn exclusive_owner_lock_is_released() {
    let t = Tree::new(0x3150434d);
    let first = t.open(false, true).unwrap();
    let e = t.open(false, true).unwrap_err();
    assert!(matches!(e,BarError::Io(ref x) if x.kind()==io::ErrorKind::WouldBlock));
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "1");
    drop(first);
    assert!(t.open(false, true).is_ok());
}
#[test]
fn guards_reject_other_devices_bound_driver_and_bad_resource() {
    let t = Tree::new(0x3150434d);
    fs::write(t.dev.join("vendor"), "0x1234").unwrap();
    assert!(t.open(true, true).is_err());
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "0");
    fs::write(t.dev.join("vendor"), "0x10ee").unwrap();
    fs::write(t.dev.join("driver"), "bound").unwrap();
    assert!(t.open(true, true).is_err());
    fs::remove_file(t.dev.join("driver")).unwrap();
    fs::write(t.dev.join("resource"), "10000000 10000fff 100\n").unwrap();
    assert!(t.open(true, true).is_err());
    assert!(!valid_bdf("../../bad"));
    assert!(!valid_bdf("0000:01:20.0"));
    assert!(!valid_bdf("0000:01:00.8"));
    assert!(!valid_bdf("0000:01:?0.0"));
}
#[test]
fn disabled_short_and_wrong_identity_leave_enable_unmodified() {
    let t = Tree::new(0x3150434d);
    assert!(t.open(false, false).is_err());
    OpenOptions::new()
        .write(true)
        .open(t.dev.join("resource0"))
        .unwrap()
        .set_len(64)
        .unwrap();
    assert!(t.open(false, true).is_err());
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "0");
    let bad = Tree::new(0xdeadbeef);
    assert!(bad.open(false, true).is_err());
    assert_eq!(fs::read_to_string(bad.dev.join("enable")).unwrap(), "0");
}
#[test]
fn diagnostic_identity_is_rejected_by_the_mcpu_client() {
    let t = Tree::new(0x31444350);
    let bar = t.open(false, true).unwrap();
    assert!(matches!(
        mcpu_pcie_control::Mailbox::connect(bar),
        Err(mcpu_pcie_control::Error::WrongDevice)
    ));
    assert_eq!(fs::read_to_string(t.dev.join("enable")).unwrap(), "0");
}
#[derive(Clone, Copy)]
enum Fault {
    None,
    Hang,
    Sequence,
    Read,
    Ack,
}
struct Replay {
    regs: [u32; 1024],
    fault: Fault,
    submits: u32,
    acks: u32,
}
impl Replay {
    fn new(fault: Fault) -> Self {
        let mut s = Self {
            regs: [0; 1024],
            fault,
            submits: 0,
            acks: 0,
        };
        s.regs[0] = 0x31444350;
        s.regs[1] = 1;
        s.regs[2] = 4;
        let bytes = include_bytes!("../fixtures/diag_snapshot.bin");
        s.load(bytes);
        s
    }
    fn load(&mut self, bytes: &[u8; 158]) {
        for (i, chunk) in bytes.chunks(4).enumerate() {
            let mut b = [0; 4];
            b[..chunk.len()].copy_from_slice(chunk);
            self.regs[0x100 / 4 + i] = u32::from_le_bytes(b);
        }
    }
}
impl RegisterIo for Replay {
    type Error = &'static str;
    fn read32(&mut self, offset: u32) -> Result<u32, Self::Error> {
        if matches!(self.fault, Fault::Read) && offset == 0x100 {
            return Err("injected read error");
        }
        Ok(self.regs[offset as usize / 4])
    }
    fn write32(&mut self, offset: u32, value: u32) -> Result<(), Self::Error> {
        self.regs[offset as usize / 4] = value;
        if offset == 0x34 {
            self.submits += 1;
            self.regs[3] = if matches!(self.fault, Fault::Sequence) {
                value.wrapping_add(1)
            } else {
                value
            };
            self.regs[2] = if matches!(self.fault, Fault::Hang) {
                1
            } else {
                6
            };
        }
        if offset == 0x38 {
            self.acks += 1;
            if !matches!(self.fault, Fault::Ack) {
                self.regs[2] = 4;
            }
        }
        Ok(())
    }
}
fn payload() -> [u8; 16] {
    *include_bytes!("../fixtures/diag_request.bin")
}
#[test]
fn rtl_generated_snapshot_decodes_and_acknowledges() {
    let mut r = Replay::new(Fault::None);
    assert_eq!(diagnostic_echo(&mut r, 7, 0xa5, payload(), 3), Ok(1));
    assert_eq!((r.submits, r.acks, r.regs[2]), (1, 1, 4));
    assert_eq!(r.regs[0x20 / 4], 0xa5e0);
    assert_eq!(r.regs[0x24 / 4], 0x03020100);
    assert_eq!(r.regs[0x30 / 4], 0x0f0e0d0c);
}
#[test]
fn malformed_snapshots_are_retained_without_ack() {
    for index in [0, 4, 5, 6, 7, 22, 27, 157] {
        let mut r = Replay::new(Fault::None);
        let mut bytes = *include_bytes!("../fixtures/diag_snapshot.bin");
        bytes[index] ^= 1;
        r.load(&bytes);
        assert_eq!(
            diagnostic_echo(&mut r, 8, 0xa5, payload(), 2),
            Err(EchoError::BadReply)
        );
        assert_eq!(r.acks, 0);
        assert_eq!(r.regs[2], 6);
    }
}
#[test]
fn timeout_never_resubmits_and_the_next_call_observes_busy() {
    let mut r = Replay::new(Fault::Hang);
    assert_eq!(
        diagnostic_echo(&mut r, 9, 0xa5, payload(), 2),
        Err(EchoError::Timeout)
    );
    assert_eq!(
        diagnostic_echo(&mut r, 10, 0xa5, payload(), 2),
        Err(EchoError::Busy)
    );
    assert_eq!((r.submits, r.acks), (1, 0));
}
#[test]
fn sequence_io_and_ack_faults_are_detected() {
    let mut r = Replay::new(Fault::Sequence);
    assert_eq!(
        diagnostic_echo(&mut r, 11, 0xa5, payload(), 2),
        Err(EchoError::WrongSequence)
    );
    assert_eq!(r.acks, 0);
    let mut r = Replay::new(Fault::Read);
    assert_eq!(
        diagnostic_echo(&mut r, 12, 0xa5, payload(), 2),
        Err(EchoError::Io("injected read error"))
    );
    assert_eq!(r.acks, 0);
    let mut r = Replay::new(Fault::Ack);
    assert_eq!(
        diagnostic_echo(&mut r, 13, 0xa5, payload(), 2),
        Err(EchoError::AckNotCleared)
    );
}
#[test]
fn wrong_device_is_rejected_before_any_write_and_counter_wrap_is_valid() {
    let mut r = Replay::new(Fault::None);
    r.regs[0] = 0x3150434d;
    assert_eq!(
        diagnostic_echo(&mut r, 14, 0xa5, payload(), 2),
        Err(EchoError::WrongDevice)
    );
    assert_eq!(r.submits, 0);
    let mut r = Replay::new(Fault::None);
    let mut bytes = *include_bytes!("../fixtures/diag_snapshot.bin");
    bytes[23..27].fill(0);
    r.load(&bytes);
    assert_eq!(diagnostic_echo(&mut r, 15, 0xa5, payload(), 2), Ok(0));
}
