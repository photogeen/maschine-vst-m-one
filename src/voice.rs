use super::*;
extern "C" {
    fn mo_new() -> *mut c_void;
    fn mo_drop(p: *mut c_void);
    fn mo_newrate(p: *mut c_void, rate: f64);
    fn mo_set(p: *mut c_void, i: i32, x: i32);
    fn mo_midi(p: *mut c_void, m: *const u8);
    fn mo_render(p: *mut c_void, l: *mut f32, r: *mut f32, n: i32);
}
pub struct Voice {
    pub p: *mut c_void,
    pub last: [f64; N],
    pub program: i32,
}
impl Voice {
    pub fn new() -> Self {
        Self {
            p: unsafe { mo_new() },
            last: [-1.; N],
            program: -1,
        }
    }
    pub fn rate(&mut self, rate: f64) {
        self.program = -1;
        self.last = [-1.; N];
        unsafe { mo_newrate(self.p, rate) }
    }
    pub fn midi(&mut self, m: &[u8; 3]) {
        unsafe { mo_midi(self.p, m.as_ptr()) }
    }
    pub fn set(&mut self, i: usize, x: f64) {
        let val = SPECS[i].plain(x).round() as i32;
        match SPECS[i].key {
            "pressure" => self.midi(&[208, val as u8, 0]),
            "mod" => self.midi(&[176, 1, val as u8]),
            "pedal" => self.midi(&[176, 64, if val > 0 { 127 } else { 0 }]),
            "pitch" => self.midi(&[224, ((val + 8192) & 127) as u8, ((val + 8192) >> 7) as u8]),

            "random" | "bank" | "preset" => (),
            _ => unsafe { mo_set(self.p, i as i32, val) },
        }
    }
    pub fn render(&mut self, l: &mut [f32], r: &mut [f32]) {
        if !l.is_empty() {
            unsafe { mo_render(self.p, l.as_mut_ptr(), r.as_mut_ptr(), l.len() as i32) }
        }
    }
}
impl Drop for Voice {
    fn drop(&mut self) {
        unsafe { mo_drop(self.p) }
    }
}
