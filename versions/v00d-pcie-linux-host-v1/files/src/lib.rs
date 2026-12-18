//! Experimental native Linux x86_64 BAR0 adapter. No DMA or Windows driver.
//! Keep the PCI device unbound and do not reconfigure/remove it while mapped.
#![cfg(all(target_os = "linux", target_arch = "x86_64"))]
use mcpu_pcie_control::RegisterIo;
use std::{
    ffi::c_void,
    fs::{self, File, OpenOptions},
    io::{self, Write},
    os::fd::AsRawFd,
    os::unix::fs::OpenOptionsExt,
    path::{Path, PathBuf},
    ptr::NonNull,
    sync::atomic::{fence, Ordering},
};
const BAR_BYTES: usize = 4096;
extern "C" {
    fn mmap(
        addr: *mut c_void,
        len: usize,
        prot: i32,
        flags: i32,
        fd: i32,
        offset: i64,
    ) -> *mut c_void;
    fn munmap(addr: *mut c_void, len: usize) -> i32;
    fn flock(fd: i32, operation: i32) -> i32;
}
#[derive(Debug)]
pub enum BarError {
    Io(io::Error),
    Rejected(&'static str),
}
impl From<io::Error> for BarError {
    fn from(e: io::Error) -> Self {
        Self::Io(e)
    }
}
impl std::fmt::Display for BarError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Io(e) => e.fmt(f),
            Self::Rejected(s) => f.write_str(s),
        }
    }
}
impl std::error::Error for BarError {}
fn reject<T>(s: &'static str) -> Result<T, BarError> {
    Err(BarError::Rejected(s))
}
fn valid_bdf(s: &str) -> bool {
    let b = s.as_bytes();
    b.len() == 12
        && b[4] == b':'
        && b[7] == b':'
        && b[10] == b'.'
        && b.iter()
            .enumerate()
            .all(|(i, c)| [4, 7, 10].contains(&i) || c.is_ascii_hexdigit())
        && u8::from_str_radix(&s[8..10], 16).is_ok_and(|n| n < 32)
        && b[11] >= b'0'
        && b[11] <= b'7'
}
fn read_hex(path: &Path) -> Result<u64, BarError> {
    u64::from_str_radix(
        fs::read_to_string(path)?.trim().trim_start_matches("0x"),
        16,
    )
    .map_err(|_| BarError::Rejected("invalid sysfs hexadecimal value"))
}
fn ensure_unbound(dir: &Path) -> Result<(), BarError> {
    match fs::symlink_metadata(dir.join("driver")) {
        Ok(_) => reject("device has a kernel driver; refusing BAR access"),
        Err(e) if e.kind() == io::ErrorKind::NotFound => Ok(()),
        Err(e) => Err(e.into()),
    }
}
#[derive(Debug)]
struct EnableGuard {
    path: PathBuf,
    changed: bool,
}
impl EnableGuard {
    fn acquire(path: PathBuf, allow: bool) -> Result<Self, BarError> {
        let count = fs::read_to_string(&path)?
            .trim()
            .parse::<u32>()
            .map_err(|_| BarError::Rejected("invalid PCI enable count"))?;
        let mut guard = Self {
            path,
            changed: false,
        };
        if allow {
            // Own one enable reference even if somebody already enabled the device.
            OpenOptions::new()
                .write(true)
                .open(&guard.path)?
                .write_all(b"1")?;
            guard.changed = true;
        } else if count == 0 {
            return reject("PCI device disabled; explicitly request --enable-device");
        }
        Ok(guard)
    }
}
impl Drop for EnableGuard {
    fn drop(&mut self) {
        if self.changed {
            if let Err(e) = OpenOptions::new()
                .write(true)
                .open(&self.path)
                .and_then(|mut f| f.write_all(b"0"))
            {
                eprintln!("Could not release our PCI enable reference: {e}");
            }
        }
    }
}
#[derive(Debug)]
pub struct LinuxBar {
    ptr: NonNull<u8>,
    _file: File,
    enable: Option<EnableGuard>,
    writable: bool,
    identity: u32,
    device_dir: PathBuf,
}
impl LinuxBar {
    pub fn open(bdf: &str, writable: bool, allow_enable: bool) -> Result<Self, BarError> {
        Self::open_at(
            Path::new("/sys/bus/pci/devices"),
            bdf,
            writable,
            allow_enable,
        )
    }
    fn open_at(
        root: &Path,
        bdf: &str,
        writable: bool,
        allow_enable: bool,
    ) -> Result<Self, BarError> {
        if !valid_bdf(bdf) {
            return reject("invalid PCI BDF; expected 0000:01:00.0");
        }
        let dir = root.join(bdf);
        if read_hex(&dir.join("vendor"))? != 0x10ee
            || ![0x7021, 0x7024].contains(&read_hex(&dir.join("device"))?)
            || read_hex(&dir.join("class"))? != 0x058000
        {
            return reject("not an expected experimental PCIe endpoint");
        }
        ensure_unbound(&dir)?;
        let resources = fs::read_to_string(dir.join("resource"))?;
        let fields: Vec<_> = resources
            .lines()
            .next()
            .unwrap_or("")
            .split_whitespace()
            .collect();
        if fields.len() != 3 {
            return reject("invalid BAR0 resource descriptor");
        }
        let mut v = [0_u64; 3];
        for (dst, src) in v.iter_mut().zip(fields) {
            *dst = u64::from_str_radix(src.trim_start_matches("0x"), 16)
                .map_err(|_| BarError::Rejected("invalid BAR0 resource number"))?;
        }
        if v[0] == 0
            || v[1].checked_sub(v[0]).and_then(|n| n.checked_add(1)) != Some(BAR_BYTES as u64)
            || v[2] & 0x200 == 0
            || v[2] & 0x100 != 0
        {
            return reject("BAR0 must be an assigned 4096-byte memory resource");
        }
        // O_NOFOLLOW prevents substituting a symlink for resource0. Rust sets CLOEXEC.
        let file = OpenOptions::new()
            .read(true)
            .write(writable)
            .custom_flags(0x20000)
            .open(dir.join("resource0"))?;
        if file.metadata()?.len() < BAR_BYTES as u64 {
            return reject("BAR0 file is shorter than its descriptor");
        }
        // Advisory exclusive ownership protects cooperating clients, not kernel binding.
        if unsafe { flock(file.as_raw_fd(), 2 | 4) } != 0 {
            return Err(io::Error::last_os_error().into());
        }
        ensure_unbound(&dir)?;
        let enable = EnableGuard::acquire(dir.join("enable"), allow_enable)?;
        let raw = unsafe {
            mmap(
                std::ptr::null_mut(),
                BAR_BYTES,
                if writable { 3 } else { 1 },
                1,
                file.as_raw_fd(),
                0,
            )
        };
        if raw as isize == -1 {
            return Err(io::Error::last_os_error().into());
        }
        let Some(ptr) = NonNull::new(raw.cast::<u8>()) else {
            unsafe {
                munmap(raw, BAR_BYTES);
            }
            return reject("unsupported null mapping");
        };
        let mut bar = Self {
            ptr,
            _file: file,
            enable: Some(enable),
            writable,
            identity: 0,
            device_dir: dir,
        };
        ensure_unbound(&bar.device_dir)?;
        bar.identity = bar.read32(0)?;
        if ![0x3150_434d, 0x3144_4350].contains(&bar.identity) || bar.read32(4)? != 1 {
            return reject("BAR0 mailbox identity/ABI mismatch");
        }
        Ok(bar)
    }
    pub fn identity(&self) -> u32 {
        self.identity
    }
    pub fn link_info(&self) -> (Option<String>, Option<String>) {
        let read = |n| {
            fs::read_to_string(self.device_dir.join(n))
                .ok()
                .map(|s| s.trim().to_owned())
        };
        (read("current_link_speed"), read("current_link_width"))
    }
    fn address(&self, offset: u32) -> Result<*mut u32, BarError> {
        if offset & 3 != 0 {
            return reject("unaligned register offset");
        }
        if offset as usize > BAR_BYTES - 4 {
            return reject("register offset outside BAR0");
        }
        Ok(unsafe { self.ptr.as_ptr().add(offset as usize).cast::<u32>() })
    }
}
impl RegisterIo for LinuxBar {
    type Error = BarError;
    fn read32(&mut self, offset: u32) -> Result<u32, BarError> {
        let ptr = self.address(offset)?;
        fence(Ordering::SeqCst);
        let value = unsafe { std::ptr::read_volatile(ptr) };
        fence(Ordering::SeqCst);
        Ok(u32::from_le(value))
    }
    fn write32(&mut self, offset: u32, value: u32) -> Result<(), BarError> {
        if !self.writable {
            return reject("mapping is read-only");
        }
        let ptr = self.address(offset)?;
        fence(Ordering::SeqCst);
        unsafe {
            std::ptr::write_volatile(ptr, value.to_le());
        }
        fence(Ordering::SeqCst);
        Ok(())
    }
}
impl Drop for LinuxBar {
    fn drop(&mut self) {
        unsafe {
            munmap(self.ptr.as_ptr().cast(), BAR_BYTES);
        }
        // Release enable ownership while still holding the resource file lock.
        drop(self.enable.take());
    }
}
#[derive(Debug, PartialEq, Eq)]
pub enum EchoError<E> {
    Io(E),
    WrongDevice,
    Busy,
    Timeout,
    WrongSequence,
    BadReply,
    AckNotCleared,
}
impl<E: std::fmt::Debug> std::fmt::Display for EchoError<E> {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{self:?}")
    }
}
impl<E: std::error::Error + 'static> std::error::Error for EchoError<E> {}
/// Diagnostic only. A timeout leaves the submitted command intact and never retries it.
pub fn diagnostic_echo<I: RegisterIo>(
    io: &mut I,
    sequence: u32,
    flags: u8,
    args: [u8; 16],
    polls: u32,
) -> Result<u32, EchoError<I::Error>> {
    if io.read32(0).map_err(EchoError::Io)? != 0x3144_4350
        || io.read32(4).map_err(EchoError::Io)? != 1
    {
        return Err(EchoError::WrongDevice);
    }
    let state = io.read32(8).map_err(EchoError::Io)?;
    if state & 3 != 0 || state & 4 == 0 {
        return Err(EchoError::Busy);
    }
    io.write32(0x20, 0xe0 | (u32::from(flags) << 8))
        .map_err(EchoError::Io)?;
    for (i, bytes) in args.chunks_exact(4).enumerate() {
        io.write32(
            0x24 + i as u32 * 4,
            u32::from_le_bytes(bytes.try_into().unwrap()),
        )
        .map_err(EchoError::Io)?;
    }
    io.read32(8).map_err(EchoError::Io)?; // Flush posted staging writes before submit.
    io.write32(0x34, sequence).map_err(EchoError::Io)?;
    for _ in 0..polls {
        if io.read32(8).map_err(EchoError::Io)? & 2 == 0 {
            std::thread::yield_now();
            continue;
        }
        if io.read32(0x0c).map_err(EchoError::Io)? != sequence {
            return Err(EchoError::WrongSequence);
        }
        if io.read32(0x10).map_err(EchoError::Io)? != 0 {
            return Err(EchoError::BadReply);
        }
        let mut snapshot = [0_u8; 158];
        for offset in (0..158).step_by(4) {
            let bytes = io
                .read32(0x100 + offset as u32)
                .map_err(EchoError::Io)?
                .to_le_bytes();
            let n = (158 - offset).min(4);
            snapshot[offset..offset + n].copy_from_slice(&bytes[..n]);
        }
        if &snapshot[..4] != b"PCD1"
            || snapshot[4..7] != [1, 0xe0, flags]
            || snapshot[7..23] != args
            || snapshot[27..].iter().any(|b| *b != 0)
        {
            return Err(EchoError::BadReply);
        }
        let count = u32::from_le_bytes(snapshot[23..27].try_into().unwrap());
        // Counter zero is allowed after u32 wrap; equality/format validation is independent of it.
        io.write32(0x38, sequence).map_err(EchoError::Io)?;
        if io.read32(8).map_err(EchoError::Io)? & 2 != 0 {
            return Err(EchoError::AckNotCleared);
        }
        return Ok(count);
    }
    Err(EchoError::Timeout)
}
#[cfg(test)]
mod tests;
