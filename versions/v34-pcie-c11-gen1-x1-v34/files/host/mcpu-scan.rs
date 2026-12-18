//! MCPU change-scan tools for the SCN1 block (v34 image): a 256 KiB on-card buffer written by an
//! on-card producer (or the host), where the MCPU compares every write with the stored word and
//! keeps a list of the 64-byte lines whose value actually changed.
//!
//! The host's job in every mode is the same: keep a mirror of the card buffer exactly up to date.
//!   filter OFF: read the whole buffer and compare (what software must do without change tracking)
//!   filter ON : ask the MCPU which lines changed, read only those, then clear the list
//! A software model of the card (same xorshift32 producer) checks the hardware and both mirrors.
//!
//!   mcpu-scan test                     correctness gate (exact dirty list, counters, mirrors)
//!   mcpu-scan bench OUT.jsonl [REPS]   filter ON vs OFF over a change-rate sweep
//!   mcpu-scan demo SECONDS on|off K HZ keep the mirror in sync HZ times/s with K writes per frame
//! Needs Administrator (device ACL) and the v34 image.

const WORDS: usize = 65536;
const LINES: usize = 4096;
const WIN: usize = 512;

fn xs(v: u32) -> u32 {
    let mut t = v ^ (v << 13);
    t ^= t >> 17;
    t ^ (t << 5)
}

/// Software model of the SCN1 block.
#[derive(Clone)]
struct Model {
    mem: Vec<u32>,
    dirty: Vec<bool>,
    list: Vec<u16>,
    x: u32,
    mask: u32,
    frames: u32,
    seen: u32,
    changed: u32,
}
impl Model {
    fn new() -> Self {
        Model { mem: vec![0; WORDS], dirty: vec![false; LINES], list: Vec::new(), x: 1, mask: !0, frames: 0, seen: 0, changed: 0 }
    }
    fn write(&mut self, a: usize, v: u32) {
        self.seen = self.seen.wrapping_add(1);
        if self.mem[a] != v {
            self.mem[a] = v;
            self.changed = self.changed.wrapping_add(1);
            let l = a >> 4;
            if !self.dirty[l] {
                self.dirty[l] = true;
                self.list.push(l as u16);
            }
        }
    }
    fn frame(&mut self, k: u32) {
        for _ in 0..k {
            let x1 = xs(self.x);
            let x2 = xs(x1);
            self.x = x2;
            let a = (x1 & 0xffff) as usize;
            let v = self.mem[a] ^ (x2 & self.mask);
            self.write(a, v);
        }
        if k > 0 {
            self.frames = self.frames.wrapping_add(1);
        }
    }
    fn clear(&mut self) {
        for &l in &self.list {
            self.dirty[l as usize] = false;
        }
        self.list.clear();
    }
    fn zero(&mut self) {
        self.mem.fill(0);
        self.dirty.fill(false);
        self.list.clear();
    }
}

#[cfg(windows)]
#[path = "../pcie.rs"]
#[allow(dead_code)] // the C11 mailbox exchange() is not used here
mod pcie;

#[cfg(windows)]
mod card {
    use super::*;
    use std::ffi::c_void;
    #[link(name = "kernel32")]
    extern "system" {
        fn GetCurrentThread() -> *mut c_void;
        fn GetThreadTimes(h: *mut c_void, c: *mut u64, e: *mut u64, k: *mut u64, u: *mut u64) -> i32;
    }
    /// CPU time (kernel + user) of the calling thread in microseconds. MMIO reads stall the core
    /// inside the driver, so they show up here (and in Task Manager) as kernel time.
    pub fn cpu_us() -> f64 {
        let (mut c, mut e, mut k, mut u) = (0, 0, 0, 0);
        // SAFETY: pseudo-handle of the current thread; four valid out pointers.
        unsafe { GetThreadTimes(GetCurrentThread(), &mut c, &mut e, &mut k, &mut u) };
        (k + u) as f64 / 10.0
    }
    pub struct Card {
        p: pcie::Pcie,
        pub words_read: u64,
    }
    impl Card {
        pub fn open() -> Card {
            let p = pcie::Pcie::open().expect("open \\\\.\\McpuBar0 (run as Administrator; driver loaded?)");
            let mut c = Card { p, words_read: 0 };
            let id = c.r(0x400);
            assert_eq!(id, 0x314e_4353, "no SCN1 change-scan block (got {id:#x}) - the v34 image is required");
            assert_eq!(c.r(0x404) & !1, 0x1004_0000, "unexpected SCN1 geometry");
            c
        }
        pub fn r(&mut self, o: u32) -> u32 {
            self.p.r32(o).unwrap_or_else(|e| panic!("read {o:#x}: {e}"))
        }
        pub fn w(&mut self, o: u32, v: u32) {
            self.p.wr(o, &[v]).unwrap_or_else(|e| panic!("write {o:#x}={v:#x}: {e}"))
        }
        fn rd(&mut self, o: u32, out: &mut [u32]) {
            self.p.rd(o, out).unwrap_or_else(|e| panic!("read {o:#x} x{}: {e}", out.len()));
        }
        pub fn idle(&mut self) {
            let mut n = 0u64;
            while self.r(0x404) & 1 != 0 {
                n += 1;
                assert!(n < 100_000_000, "SCN1 stuck busy");
            }
        }
        pub fn cmd(&mut self, c: u32) {
            self.w(0x420, c);
            self.idle();
        }
        pub fn frame(&mut self, k: u32) {
            self.w(0x414, k);
            self.cmd(1);
        }
        /// Model state for the counters/producer the card already holds (they survive restarts).
        pub fn adopt(&mut self, m: &mut Model) {
            m.frames = self.r(0x424);
            m.seen = self.r(0x428);
            m.changed = self.r(0x42c);
            m.x = self.r(0x418);
            m.mask = self.r(0x41c);
        }
        pub fn hw_list(&mut self) -> Vec<usize> {
            let count = self.r(0x410) as usize;
            let mut list = Vec::with_capacity(count);
            let mut buf = [0u32; 128];
            let mut base = 0;
            while base < count {
                let n = (count - base).min(128);
                self.w(0x40c, base as u32);
                self.rd(0x600, &mut buf[..n]);
                list.extend(buf[..n].iter().map(|&v| v as usize));
                base += n;
            }
            list
        }
        /// Filter OFF: read every word and compare. Returns words that differed.
        pub fn full_scan(&mut self, mirror: &mut [u32]) -> usize {
            let mut buf = [0u32; WIN];
            let mut n = 0;
            for win in 0..WORDS / WIN {
                self.w(0x408, (win * WIN) as u32);
                self.rd(0x800, &mut buf);
                self.words_read += WIN as u64;
                for (i, &v) in buf.iter().enumerate() {
                    let a = win * WIN + i;
                    if mirror[a] != v {
                        mirror[a] = v;
                        n += 1;
                    }
                }
            }
            n
        }
        /// Filter ON: read the dirty-line list, then only those lines (adjacent lines in one read),
        /// then clear the list. Returns (dirty lines, words that differed).
        pub fn mcpu_sync(&mut self, mirror: &mut [u32]) -> (usize, usize) {
            let mut list = self.hw_list();
            list.sort_unstable();
            let mut n = 0;
            let mut cur = usize::MAX;
            let mut buf = [0u32; WIN];
            let mut i = 0;
            while i < list.len() {
                let (l0, win) = (list[i], list[i] / 32);
                let mut j = i + 1;
                while j < list.len() && list[j] == list[j - 1] + 1 && list[j] / 32 == win {
                    j += 1;
                }
                if win != cur {
                    self.w(0x408, (win * WIN) as u32);
                    cur = win;
                }
                let words = (j - i) * 16;
                self.rd(0x800 + ((l0 % 32) * 64) as u32, &mut buf[..words]);
                self.words_read += words as u64;
                for (k, &v) in buf[..words].iter().enumerate() {
                    let a = l0 * 16 + k;
                    if mirror[a] != v {
                        mirror[a] = v;
                        n += 1;
                    }
                }
                i = j;
            }
            self.cmd(2);
            (list.len(), n)
        }
        pub fn check_counters(&mut self, m: &Model, at: &str) {
            let hw = [self.r(0x410), self.r(0x418), self.r(0x424), self.r(0x428), self.r(0x42c)];
            let sw = [m.list.len() as u32, m.x, m.frames, m.seen, m.changed];
            assert_eq!(hw, sw, "{at}: hardware [count, x, frames, seen, changed] != model");
        }
    }
}

#[cfg(windows)]
fn test() {
    use card::*;
    let mut c = Card::open();
    let mut m = Model::new();
    c.idle();
    c.w(0x41c, !0);
    c.w(0x418, 0x2545_f491);
    c.cmd(3);
    c.adopt(&mut m);
    m.zero();
    let mut mirror = vec![0xdead_beefu32; WORDS];
    let mut gate = 0;
    let mut check = |c: &mut Card, m: &mut Model, mirror: &mut Vec<u32>, at: &str, full: bool| {
        c.check_counters(m, at);
        let hw: Vec<usize> = c.hw_list();
        let sw: Vec<usize> = m.list.iter().map(|&l| l as usize).collect();
        assert_eq!(hw, sw, "{at}: dirty list (order included) != model");
        if full {
            c.full_scan(mirror);
        } else {
            c.mcpu_sync(mirror);
            m.clear();
        }
        assert!(*mirror == m.mem, "{at}: mirror != model buffer");
        gate += 1;
        println!("ok {gate:>3} {at} (lines {})", sw.len());
    };
    check(&mut c, &mut m, &mut mirror, "zero + full readback", true);
    c.cmd(2);
    m.clear();
    for (k, mask) in [(1u32, !0u32), (7, !0), (100, !0), (3000, !0), (5000, 0), (50, 0x100), (200_000, !0), (64, 1)] {
        c.w(0x41c, mask);
        m.mask = mask;
        c.frame(k);
        m.frame(k);
        check(&mut c, &mut m, &mut mirror, &format!("frame k={k} mask={mask:#x} -> MCPU sync"), false);
        c.frame(k);
        m.frame(k);
        check(&mut c, &mut m, &mut mirror, &format!("frame k={k} mask={mask:#x} -> full scan"), true);
        c.cmd(2);
        m.clear();
        if mask == 0 {
            assert!(m.list.is_empty());
        }
    }
    // host writes through the data window, a third of them rewriting the same value
    for k in 0..300u32 {
        let w = xs(k.wrapping_mul(7919) + 1);
        let a = (w & 0xffff) as usize;
        let v = if k % 3 == 0 { m.mem[a] } else { w };
        c.w(0x408, (a & !(WIN - 1)) as u32);
        c.w(0x800 + ((a % WIN) * 4) as u32, v);
        m.write(a, v);
    }
    check(&mut c, &mut m, &mut mirror, "300 host writes (100 same-value) -> MCPU sync", false);
    c.cmd(3);
    m.zero();
    check(&mut c, &mut m, &mut mirror, "zero again + full readback", true);
    println!("SCAN_TEST_PASS checks={gate}");
}

#[cfg(windows)]
fn bench(out: &str, reps: usize) {
    use card::*;
    use std::io::Write;
    let mut f = std::fs::File::create(out).unwrap();
    let mut c = Card::open();
    let mut m = Model::new();
    c.idle();
    c.w(0x41c, !0);
    c.cmd(3);
    c.adopt(&mut m);
    m.zero();
    let mut mirror = vec![0u32; WORDS];
    // (label, writes per frame, value mask). mask 0 = the producer writes but never changes a value.
    let cases: Vec<(String, u32, u32)> = std::iter::once(("writes_no_change".to_string(), 5000u32, 0u32))
        .chain([0u32, 1, 4, 16, 64, 256, 1024, 4096, 16384, 65536, 262_144].iter().map(|&k| (format!("k{k}"), k, !0u32)))
        .collect();
    println!("{:<18} {:>7} | {:>7} {:>7} | {:>10} {:>10} | {:>9} {:>9} | {:>8} | {:>9} {:>9}", "case", "writes", "lines", "words", "read ON", "read OFF", "wall ON", "wall OFF", "speedup", "cpu ON", "cpu OFF");
    for (label, k, mask) in cases {
        c.w(0x41c, mask);
        m.mask = mask;
        let mut res: [Vec<(f64, f64, u64)>; 2] = [Vec::new(), Vec::new()];
        let (mut lines, mut words) = (0, 0);
        for rep in 0..2 * reps {
            let on = rep % 2 == 0;
            c.frame(k);
            m.frame(k);
            let clocks = c.r(0x430);
            let before = c.words_read;
            let (t, cpu) = (std::time::Instant::now(), cpu_us());
            let (l, n) = if on {
                c.mcpu_sync(&mut mirror)
            } else {
                let n = c.full_scan(&mut mirror);
                (m.list.len(), n)
            };
            let (wall, cpu) = (t.elapsed().as_secs_f64() * 1e6, cpu_us() - cpu);
            if !on {
                c.cmd(2); // keep the card's list consistent; not part of the filter-OFF cost
            }
            m.clear();
            let ok = mirror == m.mem;
            assert!(ok, "{label} rep {rep}: mirror != model");
            c.check_counters(&m, &label);
            let read = c.words_read - before;
            (lines, words) = (l, n);
            res[on as usize].push((wall, cpu, read));
            writeln!(f, "{{\"case\":\"{label}\",\"writes\":{k},\"mask\":{mask},\"filter\":\"{}\",\"rep\":{rep},\"dirty_lines\":{l},\"changed_words\":{n},\"words_read\":{read},\"wall_us\":{wall:.1},\"cpu_us\":{cpu:.1},\"frame_clocks\":{clocks},\"mirror_ok\":{ok}}}", if on { "on" } else { "off" }).unwrap();
        }
        let med = |v: &mut Vec<(f64, f64, u64)>, i: usize| {
            let mut x: Vec<f64> = v.iter().map(|r| if i == 0 { r.0 } else { r.1 }).collect();
            x.sort_by(f64::total_cmp);
            x[x.len() / 2]
        };
        let (won, woff) = (med(&mut res[1], 0), med(&mut res[0], 0));
        let (con, coff) = (med(&mut res[1], 1), med(&mut res[0], 1));
        println!("{label:<18} {k:>7} | {lines:>7} {words:>7} | {:>10} {:>10} | {:>7.0}us {:>7.0}us | {:>7.1}x | {:>7.0}us {:>7.0}us", res[1][0].2, res[0][0].2, won, woff, woff / won, con, coff);
    }
    println!("SCAN_BENCH_DONE all mirrors matched the model; rows in {out}");
}

#[cfg(windows)]
fn demo(secs: f64, on: bool, k: u32, hz: f64) {
    use card::*;
    let mut c = Card::open();
    let mut m = Model::new();
    c.idle();
    c.w(0x41c, !0);
    c.cmd(3);
    c.adopt(&mut m);
    m.zero();
    let mut mirror = vec![0u32; WORDS];
    println!("demo: filter {} - {k} producer writes per frame, target {hz} syncs/s, {secs} s. Watch Task Manager (CPU) now.", if on { "ON (MCPU tells the CPU what changed)" } else { "OFF (CPU scans the whole buffer)" });
    let start = std::time::Instant::now();
    let period = std::time::Duration::from_secs_f64(1.0 / hz);
    let mut next = start;
    let (mut syncs, mut sec_syncs, mut sec_cpu, mut sec_start, mut lat_sum) = (0u64, 0u64, cpu_us(), std::time::Instant::now(), 0.0);
    let mut late = 0u64;
    while start.elapsed().as_secs_f64() < secs {
        c.frame(k);
        m.frame(k);
        let t = std::time::Instant::now();
        if on {
            c.mcpu_sync(&mut mirror);
        } else {
            c.full_scan(&mut mirror);
            c.cmd(2);
        }
        lat_sum += t.elapsed().as_secs_f64() * 1e3;
        m.clear();
        assert!(mirror == m.mem, "mirror diverged from the model");
        syncs += 1;
        sec_syncs += 1;
        next += period;
        let now = std::time::Instant::now();
        if next > now {
            std::thread::sleep(next - now);
        } else {
            late += 1;
            next = now;
        }
        if sec_start.elapsed().as_secs_f64() >= 1.0 {
            let el = sec_start.elapsed().as_secs_f64();
            let cpu = (cpu_us() - sec_cpu) / (el * 1e6) * 100.0;
            println!("{:>5.1}s  syncs/s {:>6.1}  sync {:>8.3} ms  CPU {:>5.1}% of one core  mirror exact", start.elapsed().as_secs_f64(), sec_syncs as f64 / el, lat_sum / sec_syncs as f64, cpu);
            (sec_syncs, sec_cpu, sec_start, lat_sum) = (0, cpu_us(), std::time::Instant::now(), 0.0);
        }
    }
    println!("DEMO_DONE syncs={syncs} missed_deadlines={late} mirror matched the model after every sync");
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    #[cfg(windows)]
    match a.get(1).map(String::as_str) {
        Some("test") => return test(),
        Some("bench") => return bench(&a[2], a.get(3).map_or(5, |s| s.parse().unwrap())),
        Some("demo") => {
            let secs = a.get(2).map_or(30.0, |s| s.parse().unwrap());
            let on = a.get(3).map_or(true, |s| s == "on");
            let k = a.get(4).map_or(64, |s| s.parse().unwrap());
            let hz = a.get(5).map_or(30.0, |s| s.parse().unwrap());
            return demo(secs, on, k, hz);
        }
        _ => {}
    }
    eprintln!("usage: mcpu-scan test | bench OUT.jsonl [REPS] | demo SECONDS on|off K HZ   (as Administrator, v34 image)");
    let _ = a;
    std::process::exit(2);
}

#[cfg(test)]
mod tests {
    use super::*;
    /// Cross-check against the RTL testbench (tb_scan.sv, xsim): from a zeroed buffer with seed
    /// 0x2545f491 and full mask, 3000 producer writes dirty 2144 lines; 200000 more saturate all 4096.
    #[test]
    fn model_matches_rtl_testbench() {
        let mut m = Model::new();
        m.x = 0x2545_f491;
        m.frame(3000);
        assert_eq!(m.list.len(), 2144);
        m.frame(200_000);
        assert_eq!(m.list.len(), 4096);
        m.clear();
        assert!(m.list.is_empty() && !m.dirty.iter().any(|&d| d));
    }
    #[test]
    fn mask_zero_changes_nothing() {
        let mut m = Model::new();
        m.mask = 0;
        m.frame(5000);
        assert!(m.list.is_empty());
        assert_eq!((m.seen, m.changed, m.frames), (5000, 0, 1));
    }
}
