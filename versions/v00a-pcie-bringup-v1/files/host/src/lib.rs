#![no_std]
//! Control mailbox only. RegisterIo must implement ordered device I/O, not ordinary RAM accesses.
//! One exclusive owner per physical mailbox. No PCIe driver or DMA backend is supplied here.
pub trait RegisterIo {
    type Error;
    fn read32(&mut self, offset: u32) -> Result<u32, Self::Error>;
    fn write32(&mut self, offset: u32, value: u32) -> Result<(), Self::Error>;
}
#[derive(Debug, PartialEq, Eq)]
pub enum Error<E> {
    Io(E),
    WrongDevice,
    Busy,
    Timeout,
    WrongSequence,
    InvalidSnapshot,
}
#[derive(Clone, Copy)]
pub struct Command {
    pub op: u8,
    pub flags: u8,
    pub args: [u8; 16],
}
#[derive(Debug, PartialEq, Eq)]
pub struct Reply {
    pub sequence: u32,
    pub status: u8,
    pub snapshot: [u8; 158],
}
pub struct Mailbox<I> {
    io: I,
}
impl<I: RegisterIo> Mailbox<I> {
    pub fn connect(mut io: I) -> Result<Self, Error<I::Error>> {
        if io.read32(0).map_err(Error::Io)? != 0x3150_434d || io.read32(4).map_err(Error::Io)? != 1
        {
            return Err(Error::WrongDevice);
        }
        Ok(Self { io })
    }
    pub fn start(&mut self, sequence: u32, command: Command) -> Result<(), Error<I::Error>> {
        let state = self.io.read32(8).map_err(Error::Io)?;
        if state & 3 != 0 || state & 4 == 0 {
            return Err(Error::Busy);
        }
        self.io
            .write32(
                0x20,
                u32::from(command.op) | (u32::from(command.flags) << 8),
            )
            .map_err(Error::Io)?;
        for (i, word) in command.args.chunks_exact(4).enumerate() {
            let value = u32::from_le_bytes([word[0], word[1], word[2], word[3]]);
            self.io
                .write32(0x24 + i as u32 * 4, value)
                .map_err(Error::Io)?;
        }
        // An ordered read flushes posted staging writes before the submit doorbell.
        self.io.read32(8).map_err(Error::Io)?;
        self.io.write32(0x34, sequence).map_err(Error::Io)
    }
    /// Timeout leaves the in-flight command/result intact; it never resubmits or resets it.
    pub fn complete(&mut self, sequence: u32, polls: u32) -> Result<Reply, Error<I::Error>> {
        for _ in 0..polls {
            if self.io.read32(8).map_err(Error::Io)? & 2 == 0 {
                continue;
            }
            if self.io.read32(0x0c).map_err(Error::Io)? != sequence {
                return Err(Error::WrongSequence);
            }
            let status = self.io.read32(0x10).map_err(Error::Io)? as u8;
            let mut snapshot = [0u8; 158];
            for i in 0..40 {
                let word = self
                    .io
                    .read32(0x100 + i * 4)
                    .map_err(Error::Io)?
                    .to_le_bytes();
                let start = i as usize * 4;
                let length = core::cmp::min(4, 158 - start);
                snapshot[start..start + length].copy_from_slice(&word[..length]);
            }
            if &snapshot[..4] != b"MCN8" || snapshot[7] != 10 {
                return Err(Error::InvalidSnapshot);
            }
            self.io.write32(0x38, sequence).map_err(Error::Io)?;
            // Confirm acknowledgement reached the device before returning its result to the caller.
            if self.io.read32(8).map_err(Error::Io)? & 2 != 0 {
                return Err(Error::Busy);
            }
            return Ok(Reply {
                sequence,
                status,
                snapshot,
            });
        }
        Err(Error::Timeout)
    }
    pub fn into_inner(self) -> I {
        self.io
    }
}
#[cfg(test)]
mod tests {
    extern crate std;
    use super::*;
    use std::vec::Vec;
    #[derive(Default)]
    struct Fake {
        writes: Vec<(u32, u32)>,
        state: u32,
        sequence: u32,
        invalid: bool,
        wrong_device: bool,
    }
    impl RegisterIo for Fake {
        type Error = ();
        fn read32(&mut self, offset: u32) -> Result<u32, ()> {
            Ok(match offset {
                0 => {
                    if self.wrong_device {
                        0
                    } else {
                        0x3150_434d
                    }
                }
                4 => 1,
                8 => self.state,
                0x0c => self.sequence,
                0x10 => 5,
                0x100 => {
                    if self.invalid {
                        0
                    } else {
                        0x384e_434d
                    }
                }
                0x104 => 10 << 24,
                0x108..=0x19c => offset,
                _ => panic!("unexpected read"),
            })
        }
        fn write32(&mut self, offset: u32, value: u32) -> Result<(), ()> {
            self.writes.push((offset, value));
            if offset == 0x38 {
                self.state &= !2;
            }
            Ok(())
        }
    }
    fn command() -> Command {
        Command {
            op: 10,
            flags: 3,
            args: [0x12; 16],
        }
    }
    #[test]
    fn staging_is_little_endian_and_submit_is_last() {
        let mut m = Mailbox::connect(Fake {
            state: 4,
            ..Fake::default()
        })
        .unwrap();
        m.start(0x1234, command()).unwrap();
        assert_eq!(
            m.into_inner().writes,
            [
                (0x20, 0x30a),
                (0x24, 0x12121212),
                (0x28, 0x12121212),
                (0x2c, 0x12121212),
                (0x30, 0x12121212),
                (0x34, 0x1234)
            ]
        );
    }
    #[test]
    fn rejects_busy_pending_or_unready_without_writes() {
        for state in [0, 1, 2, 3, 5, 6, 7] {
            let mut m = Mailbox::connect(Fake {
                state,
                ..Fake::default()
            })
            .unwrap();
            assert_eq!(m.start(1, command()), Err(Error::Busy));
            assert!(m.into_inner().writes.is_empty());
        }
    }
    #[test]
    fn timeout_never_discards_or_retries() {
        let mut m = Mailbox::connect(Fake {
            state: 1,
            ..Fake::default()
        })
        .unwrap();
        assert_eq!(m.complete(1, 5), Err(Error::Timeout));
        assert!(m.into_inner().writes.is_empty());
    }
    #[test]
    fn wrong_sequence_retains_result() {
        let mut m = Mailbox::connect(Fake {
            state: 2,
            sequence: 7,
            ..Fake::default()
        })
        .unwrap();
        assert_eq!(m.complete(8, 1), Err(Error::WrongSequence));
        assert!(m.into_inner().writes.is_empty());
    }
    #[test]
    fn invalid_snapshot_retains_result() {
        let mut m = Mailbox::connect(Fake {
            state: 2,
            sequence: 7,
            invalid: true,
            ..Fake::default()
        })
        .unwrap();
        assert_eq!(m.complete(7, 1), Err(Error::InvalidSnapshot));
        assert!(m.into_inner().writes.is_empty());
    }
    #[test]
    fn valid_response_is_copied_before_matching_ack() {
        let mut m = Mailbox::connect(Fake {
            state: 2,
            sequence: 7,
            ..Fake::default()
        })
        .unwrap();
        let reply = m.complete(7, 1).unwrap();
        assert_eq!(reply.status, 5);
        assert_eq!(&reply.snapshot[..4], b"MCN8");
        assert_eq!(reply.snapshot[7], 10);
        assert_eq!(m.into_inner().writes, [(0x38, 7)]);
    }
    #[test]
    fn rejects_other_device() {
        assert!(matches!(
            Mailbox::connect(Fake {
                wrong_device: true,
                ..Fake::default()
            }),
            Err(Error::WrongDevice)
        ));
    }
}
