// Offline VST3 host. Runs without opening audio devices or the Maschine project.
use std::{
    ffi::{c_char, c_void, CStr, CString},
    mem::zeroed,
    ptr::null_mut,
};
use vst3::{Class, ComPtr, ComWrapper, Interface, Steinberg::Vst::*, Steinberg::*};
extern "C" {
    fn dlopen(path: *const c_char, flags: i32) -> *mut c_void;
    fn dlsym(handle: *mut c_void, name: *const c_char) -> *mut c_void;
    fn dlerror() -> *const c_char;
}
struct Snapshot(std::cell::Cell<[f64; 40]>);
impl Class for Snapshot {
    type Interfaces = (IBStream,);
}
impl IBStreamTrait for Snapshot {
    unsafe fn read(&self, p: *mut c_void, n: i32, count: *mut i32) -> i32 {
        if n != 320 {
            return kResultFalse;
        }
        std::ptr::copy_nonoverlapping(self.0.get().as_ptr() as *const u8, p.cast(), 320);
        if !count.is_null() {
            *count = n;
        }
        kResultOk
    }
    unsafe fn write(&self, p: *mut c_void, n: i32, count: *mut i32) -> i32 {
        if n != 320 {
            return kResultFalse;
        }
        self.0.set(std::ptr::read_unaligned(p.cast()));
        if !count.is_null() {
            *count = n;
        }
        kResultOk
    }
    unsafe fn seek(&self, _: i64, _: i32, _: *mut i64) -> i32 {
        kNotImplemented
    }
    unsafe fn tell(&self, _: *mut i64) -> i32 {
        kNotImplemented
    }
}
struct Notes(i32);
impl Class for Notes {
    type Interfaces = (IEventList,);
}
impl IEventListTrait for Notes {
    unsafe fn getEventCount(&self) -> i32 {
        1
    }
    unsafe fn getEvent(&self, _i: i32, e: *mut Event) -> tresult {
        let i = self.0;
        *e = zeroed();
        (*e).r#type = i as u16;
        if i == 0 {
            (*e).sampleOffset = 32;
            (*e).__field0.noteOn.pitch = 48;
            (*e).__field0.noteOn.velocity = 0.8;
        } else {
            (*e).sampleOffset = 32;
            (*e).__field0.noteOff.pitch = 48;
        }
        kResultOk
    }
    unsafe fn addEvent(&self, _: *mut Event) -> tresult {
        kNotImplemented
    }
}
struct Change(u32, f64);
impl Class for Change {
    type Interfaces = (IParamValueQueue,);
}
impl IParamValueQueueTrait for Change {
    unsafe fn getParameterId(&self) -> u32 {
        self.0
    }
    unsafe fn getPointCount(&self) -> i32 {
        1
    }
    unsafe fn getPoint(&self, _: i32, t: *mut i32, x: *mut f64) -> tresult {
        *t = 0;
        *x = self.1;
        kResultOk
    }
    unsafe fn addPoint(&self, _: i32, _: f64, _: *mut i32) -> tresult {
        kNotImplemented
    }
}
struct Changes(Vec<ComPtr<IParamValueQueue>>);
impl Class for Changes {
    type Interfaces = (IParameterChanges,);
}
impl IParameterChangesTrait for Changes {
    unsafe fn getParameterCount(&self) -> i32 {
        self.0.len() as i32
    }
    unsafe fn getParameterData(&self, i: i32) -> *mut IParamValueQueue {
        self.0[i as usize].as_ptr()
    }
    unsafe fn addParameterData(&self, _: *const u32, _: *mut i32) -> *mut IParamValueQueue {
        null_mut()
    }
}
thread_local! {static VALUES:std::cell::RefCell<[u64;40]>=const {std::cell::RefCell::new([0;40])};static KEY:std::cell::Cell<usize>=const {std::cell::Cell::new(0)};}
struct Sink;
impl Class for Sink {
    type Interfaces = (IParamValueQueue,);
}
impl IParamValueQueueTrait for Sink {
    unsafe fn getParameterId(&self) -> u32 {
        KEY.get() as u32
    }
    unsafe fn getPointCount(&self) -> i32 {
        0
    }
    unsafe fn getPoint(&self, _: i32, _: *mut i32, _: *mut f64) -> i32 {
        kNotImplemented
    }
    unsafe fn addPoint(&self, _: i32, x: f64, idx: *mut i32) -> i32 {
        assert!((0.0..=1.0).contains(&x));
        VALUES.with_borrow_mut(|v| v[KEY.get()] = x.to_bits());
        *idx = 0;
        kResultOk
    }
}
struct Output(ComPtr<IParamValueQueue>);
impl Class for Output {
    type Interfaces = (IParameterChanges,);
}
impl IParameterChangesTrait for Output {
    unsafe fn getParameterCount(&self) -> i32 {
        0
    }
    unsafe fn getParameterData(&self, _: i32) -> *mut IParamValueQueue {
        null_mut()
    }
    unsafe fn addParameterData(&self, id: *const u32, idx: *mut i32) -> *mut IParamValueQueue {
        KEY.set(*id as usize);
        *idx = 0;
        self.0.as_ptr()
    }
}
fn main() {
    unsafe {
        let file = CString::new(std::env::args().nth(1).unwrap()).unwrap();
        let h = dlopen(file.as_ptr(), 2);
        if h.is_null() {
            panic!("{:?}", CStr::from_ptr(dlerror()))
        }
        let get: extern "system" fn() -> *mut IPluginFactory =
            std::mem::transmute(dlsym(h, c"GetPluginFactory".as_ptr()));
        let f = ComPtr::from_raw(get()).unwrap();
        let f2 = f.cast::<IPluginFactory2>().unwrap();
        let mut info: PClassInfo2 = zeroed();
        assert_eq!(f2.getClassInfo2(0, &mut info), 0);
        println!(
            "{:?} {:?}",
            CStr::from_ptr(info.name.as_ptr()),
            CStr::from_ptr(info.subCategories.as_ptr())
        );
        let mut factory_info: PFactoryInfo = zeroed();
        assert_eq!(f.getFactoryInfo(&mut factory_info), 0);
        assert_eq!(
            CStr::from_ptr(factory_info.vendor.as_ptr()),
            c"CreativeCave"
        );
        assert_eq!(CStr::from_ptr(info.vendor.as_ptr()), c"CreativeCave");
        println!("Vendor CreativeCave (factory and class)");
        let mut raw = null_mut();
        assert_eq!(
            f.createInstance(
                info.cid.as_ptr().cast(),
                IComponent::IID.as_ptr().cast(),
                &mut raw
            ),
            0
        );
        let comp = ComPtr::from_raw(raw as *mut IComponent).unwrap();
        assert_eq!(comp.initialize(null_mut()), 0);
        let mut cid = zeroed();
        assert_eq!(comp.getControllerClassId(&mut cid), 0);
        assert_eq!(
            f.createInstance(
                cid.as_ptr().cast(),
                IEditController::IID.as_ptr().cast(),
                &mut raw
            ),
            0
        );
        let ctrl = ComPtr::from_raw(raw as *mut IEditController).unwrap();
        ctrl.initialize(null_mut());
        assert_eq!(ctrl.getParameterCount(), 40);
        for i in 0..40 {
            let mut p = zeroed();
            assert_eq!(ctrl.getParameterInfo(i, &mut p), 0);
            assert_eq!(p.id, i as u32);
            if i < 3 {
                println!(
                    "{}: {}",
                    i + 1,
                    String::from_utf16_lossy(&p.title).trim_end_matches('\0')
                );
            }
            assert!((0.0..=1.0).contains(&p.defaultNormalizedValue));
        }
        let mut info: ParameterInfo = zeroed();
        assert_eq!(ctrl.getParameterInfo(0, &mut info), 0);
        let text = |id, x| {
            let mut s = [0; 128];
            assert_eq!(ctrl.getParamStringByValue(id, x, &mut s), 0);
            String::from_utf16_lossy(&s)
                .trim_end_matches('\0')
                .to_owned()
        };
        let mut programs = Vec::new();
        let mut starts = Vec::new();
        let total = text(0, 0.)
            .split('/')
            .nth(1)
            .unwrap()
            .split_whitespace()
            .next()
            .unwrap()
            .parse::<i32>()
            .unwrap();
        for bank in 0..total {
            let b = bank as f64 / (total - 1).max(1) as f64;
            ctrl.setParamNormalized(0, b);
            let name = text(0, b);
            let size = name
                .rsplit('(')
                .next()
                .unwrap()
                .trim_end_matches(')')
                .parse::<i32>()
                .unwrap();
            assert!((1..=100).contains(&size));
            starts.push(programs.len() as i32);
            println!("{}", name);
            for slot in 0..size {
                let x = slot as f64 / (size - 1).max(1) as f64;
                let label = text(1, x);
                if std::env::args().any(|a| a == "--labels") {
                    println!("LABEL {} {}", bank, label);
                }
                assert!(label.starts_with(&format!("{:02} ", slot)), "{}", label);
                programs.push((b, x));
            }
        }
        assert!(programs.len() >= 200);
        let silent = std::env::args().any(|a| a == "--silent");
        let last = programs.len() as i32 - 1;
        println!("{} banks, {} slots verified", total, last + 1);
        ctrl.setParamNormalized(0, 0.);
        let stream = |v| {
            ComWrapper::new(Snapshot(std::cell::Cell::new(v)))
                .to_com_ptr::<IBStream>()
                .unwrap()
        };
        let initial = stream([0.; 40]);
        assert_eq!(comp.getState(initial.as_ptr()), 0);
        let saved = stream([0.; 40]);
        let expanded = text(0, 1.).contains("Plus+1 C");
        let old_count = if expanded { total - 2 } else { total };
        for bank in 0..old_count {
            let mut old = [0.; 40];
            old[0] = bank as f64 / (old_count - 1) as f64;
            old[1] = 1.;
            let state = stream(old);
            assert_eq!(comp.setState(state.as_ptr()), 0);
            assert_eq!(comp.getState(saved.as_ptr()), 0);
            for restored in [&state, &saved] {
                assert_eq!(ctrl.setComponentState(restored.as_ptr()), 0);
                assert!((ctrl.getParamNormalized(0) - bank as f64 / (total - 1) as f64).abs() < 1e-10);
                assert_eq!(ctrl.getParamNormalized(1), 1.);
            }
        }
        let mut legacy = [0.34; 40];
        legacy[0] = 0.;
        let edited = stream(legacy);
        assert_eq!(comp.setState(edited.as_ptr()), 0);
        assert_eq!(comp.getState(saved.as_ptr()), 0);
        assert_eq!(ctrl.setComponentState(saved.as_ptr()), 0);
        for id in 0..40 {
            assert_eq!(ctrl.getParamNormalized(id), legacy[id as usize]);
        }
        assert_eq!(comp.setState(initial.as_ptr()), 0);
        assert_eq!(ctrl.setComponentState(initial.as_ptr()), 0);
        let sink = ComWrapper::new(Sink)
            .to_com_ptr::<IParamValueQueue>()
            .unwrap();
        let outchanges = ComWrapper::new(Output(sink))
            .to_com_ptr::<IParameterChanges>()
            .unwrap();
        assert_eq!(comp.getBusCount(1, 0), 1);
        assert_eq!(comp.getBusCount(0, 1), 1);
        let audio = comp.cast::<IAudioProcessor>().unwrap();
        let off = ComWrapper::new(Notes(1))
            .to_com_ptr::<IEventList>()
            .unwrap();
        let notes = ComWrapper::new(Notes(0))
            .to_com_ptr::<IEventList>()
            .unwrap();

        for rate in [44100., 48000., 88200., 96000.] {
            let mut setup: ProcessSetup = zeroed();
            setup.sampleRate = rate;
            setup.maxSamplesPerBlock = 4096;
            assert_eq!(audio.setupProcessing(&mut setup), 0);
            comp.setActive(1);
            audio.setProcessing(1);
            let mut l = [0f32; 4096];
            let mut r = l;
            let mut ptrs = [l.as_mut_ptr(), r.as_mut_ptr()];
            let mut out: AudioBusBuffers = zeroed();
            out.numChannels = 2;
            out.__field0.channelBuffers32 = ptrs.as_mut_ptr();
            let mut d: ProcessData = zeroed();
            d.numOutputs = 1;
            d.numSamples = 128;
            d.outputs = &mut out;
            d.outputParameterChanges = outchanges.as_ptr();
            let mut snapshots = std::collections::BTreeSet::new();
            let sample_banks = rate == 48000. && std::env::args().any(|a| a == "--sample-banks");
            let sequence = [0, 1, 2, 3, 2, 1, 8, 9, 10, 9, 48, 49, 50, 49];
            let sample_presets =
                rate == 48000. && std::env::args().any(|a| a == "--sample-presets");
            let count = if sample_presets {
                sequence.len() as i32
            } else if sample_banks {
                total
            } else if rate == 48000. && std::env::args().any(|a| a == "--all") {
                last + 1
            } else {
                1
            };
            let start = std::time::Instant::now();
            let mut blocks = 0;

            let mut previous_bank = ctrl.getParamNormalized(0);
            for k in 0..count {
                let patch = if sample_presets {
                    sequence[k as usize] % (last + 1)
                } else if sample_banks {
                    starts[k as usize]
                } else {
                    (k + 1) % count
                };
                let (bank, slot) = programs[patch as usize];
                let changes = ComWrapper::new(Changes(
                    if previous_bank == bank {
                        vec![Change(1, slot)]
                    } else {
                        previous_bank = bank;
                        vec![Change(0, bank), Change(1, slot)]
                    }
                    .into_iter()
                    .map(|c| ComWrapper::new(c).to_com_ptr::<IParamValueQueue>().unwrap())
                    .collect(),
                ))
                .to_com_ptr::<IParameterChanges>()
                .unwrap();
                let mut peak = [0f32; 2];
                let mut capture = Vec::new();
                let length = (rate / 128. * 1.8) as i32;
                for i in 0..length {
                    d.inputEvents = if i == length / 5 {
                        notes.as_ptr()
                    } else if i == length * 3 / 4 {
                        off.as_ptr()
                    } else {
                        null_mut()
                    };
                    d.inputParameterChanges = if i == 0 { changes.as_ptr() } else { null_mut() };
                    assert_eq!(audio.process(&mut d), 0);
                    for (ch, buf) in [&l, &r].iter().enumerate() {
                        for x in &buf[..128] {
                            assert!(x.is_finite());
                            if i >= length / 5 {
                                peak[ch] = peak[ch].max(x.abs());
                            }
                        }
                    }
                    if i > length / 2 && i < length * 3 / 4 {
                        capture.extend_from_slice(&l[..128]);
                    }
                    blocks += 1;
                }
                let energy = capture.iter().map(|&x| (x as f64).powi(2)).sum::<f64>();
                let diff = capture
                    .windows(2)
                    .map(|w| ((w[1] - w[0]) as f64).powi(2))
                    .sum::<f64>();
                println!(
                    "{} Hz program {} peak {:?} slope {:.5}",
                    rate,
                    patch,
                    peak,
                    (diff / energy.max(1e-18)).sqrt()
                );
                if silent {
                    assert!(peak.iter().all(|v| *v == 0.));
                } else if count == 1 {
                    assert!(peak.iter().all(|v| *v > 0.00001));
                }
                assert_eq!(comp.getState(saved.as_ptr()), 0);
                assert_eq!(ctrl.setComponentState(saved.as_ptr()), 0);
                assert!((ctrl.getParamNormalized(0) - bank).abs() < 1e-10);
                assert!((ctrl.getParamNormalized(1) - slot).abs() < 1e-10);
                assert!((ctrl.getParamNormalized(2) - 2. / 3.).abs() < 1e-8);
                snapshots.insert(VALUES.with_borrow(|a| a[4..].to_vec()));
            }
            println!(
                "{} snapshots, {} blocks in {:?}",
                snapshots.len(),
                blocks,
                start.elapsed()
            );
            audio.setProcessing(0);
            comp.setActive(0);
        }
        ctrl.terminate();
        comp.terminate();
    }
}
