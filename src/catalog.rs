// One immutable library per loaded VST3. Publish only display strings in RAM,
// off the audio thread, so PANEL can show adjacent rows without moving a knob.
use std::ffi::CStr;
use std::fs;
use std::io::{self, Write};
use std::os::unix::fs::OpenOptionsExt;

pub fn publish() {
    static DONE: std::sync::Once = std::sync::Once::new();
    DONE.call_once(|| {
        let path = "/tmp/creativecave-mone-v1.tsv";
        let temp = format!("{path}.{}", std::process::id());
        let Ok(mut f) = fs::OpenOptions::new()
            .create_new(true)
            .write(true)
            .mode(0o600)
            .open(&temp)
        else {
            return;
        };
        let mut write = || -> io::Result<()> {
            let mut out = io::BufWriter::new(&mut f);
            unsafe {
                for b in 0..super::mo_banks() {
                    let name = CStr::from_ptr(super::mo_bank_name(b)).to_string_lossy();
                    write!(out, "{name}")?;
                    for i in super::mo_start(b)..super::mo_start(b + 1) {
                        let label = CStr::from_ptr(super::mo_name(i)).to_string_lossy();
                        write!(out, "\t{label}")?;
                    }
                    writeln!(out)?;
                }
            }
            out.flush()?;
            fs::rename(&temp, path)
        };
        if write().is_err() {
            let _ = fs::remove_file(temp);
        }
    });
}
