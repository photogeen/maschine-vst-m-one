# M-ONE for Maschine+

A CreativeCave port of [Fullban’s M-One for MPC](https://github.com/fullbann/mpc-vst-m-one), powered by [Michi71’s PicoFaceM1 engine](https://github.com/fullbann/mpc-vst-m-one/tree/8eebce7d774401663628fd0fc2fdc566172a612f/src/m1). M-ONE brings the ROM-based workstation to standalone Maschine+ with two displays, eight touch-sensitive encoders and five pages.

![M-ONE on Maschine+](screens/preview-1.png)

**PANEL update 0.1.2** · The olive LCD sits above the controls. Use the paired arrow keys as a visual guide while browsing, and follow the red indicators and ribbed faders when editing. Update both the artwork and shared PANEL using the Chrome installer with PANEL enabled or the new ZIP and Setup.html. The audio binary is unchanged.

**Preview 0.1.2 · NativeOS 2.4 · Maschine 3.7.3 · Linux x86-64**

[Download the SD ZIP](https://github.com/photogeen/maschine-vst-m-one/releases/download/v0.1.2/M-ONE-0.1.2-MaschinePlus.zip) · [CreativeCave gallery](https://photogeen.github.io/creativecave-plugins/)

Browse 100 programs and 100 combinations from your M1 ALL DATA dump, plus ten Fullban presets. The optional [Plus+1 board](#optional-plus1-board) adds another 200 sounds.

**Your original M1 files are required for every sound.** Without a complete set, the instrument displays NO M1 ROMS and remains silent. Fullban’s ten Preview programs are parameter settings and rely on the same ROMs. No Korg data is included.

## Install

1. Save your project and back up the card. Extract the MaschinePlus ZIP. Merge the Native Instruments folder into the SD root, preserving other instruments.
2. Place the files below directly in `Native Instruments/VST/M-ONE.vst3/Contents/Resources/ROMs/`. On macOS use Show Package Contents.
3. Enable **Settings → System → Advanced → Custom VSTs** and select **RESCAN**. Save and restart after changing ROMs or banks. Choose **Instrument → VST3 → CreativeCave → M-ONE** in the first Sound slot.
4. For the interactive displays, export Custom Resources and run the included Setup.html locally. Select your Built-in/3.7.3 export. If you have MINI-JV, supply your existing catalog.tsv to preserve its patch names. Merge the private setup ZIP onto the card and reload Custom Resources. Screen button 4 opens PANEL and button 1 returns.

| Required file | Contents |
| --- | --- |
| IC36.bin through IC43.bin | Eight PCM chips, 524,288 bytes each |
| IC30.bin | Coefficients, 65,536 bytes. IC20.bin or IC26.bin also works. |
| IC32.bin and IC23.bin | Original M1 OS Rev 19, 65,536 bytes each. The loader recognizes the two halves by content. |
| One .syx file | M1 ALL DATA dump with programs, combinations and drum kits. See [Korg Factory Preload Data](https://www.korg.com/us/support/download/software/1/139/3374/) and its license. |

Keep ROMs and dumps private.

### Optional Plus+1 board

Keep the original Rev 19 files in `Resources/ROMs`. Create a sibling folder named `Resources/Plus1` and copy your seven board dumps into it, using these exact filenames.

- `U201.bin` through `U204.bin` (1 MiB each)
- `plus+1_lsb.bin` and `plus+1_msb.bin` (64 KiB each)
- `plus+1_prog_card.bin` (32 KiB)

Restart Maschine+. M-ONE checks the complete set against the supported board revision. Missing or mismatched files leave the base instrument available. **Plus+1 P** and **Plus+1 C** follow the existing banks with 100 programs and 100 combinations. They use 46 extra multisounds and 45 extra drum samples. Existing 0.1.0 plug-in states retain their bank when adding the board. Check recorded BANK automation because the host normalizes its range. Keep the same board files installed when reopening Plus+1 projects.

## Play

Touch BANK or PRESET and turn to scroll. **Factory P** holds 100 programs and **Factory C** holds 100 combinations. Slots run from 00 to 99. M-ONE reads the names from the loaded files. The temporary name list is built locally on startup.

![Bank selector](screens/bank-list.png)
![Program selector](screens/preset-list.png)

| Button | Page | Controls |
| --- | --- | --- |
| 2 | Player | Bank, preset, level, random, effects, FX amount, cutoff, filter EG |
| 3 | Quick Edit | Attack, decay, sustain, release, vibrato, bend, mod wheel, damper |
| 4 | Effects | Routing, FX 1 type and switch, FX 2 type and switch, pan, pressure, width |
| 5 | Effect 1 | Six type-dependent parameters and left and right balances |
| 6 | Effect 2 | Six type-dependent parameters and left and right balances |

The eight sound offsets start at zero. Turn RANDOM from Off to Roll for a new selection, then back to rearm. Effect overrides start at the stored setting at the far left. The other positions select the 33 types and their individual settings. An unused parameter shows two dashes. Changing a program resets sound offsets and effect overrides. Level, pan, width and the master effects switch persist.

![Browser view](screens/overview.png)

## Extra banks

Place .m1b files in `Contents/Resources/Banks/<author>/`. Use short filenames and lowercase .m1b extensions. A bank with combinations also gets a separate C entry. The included Fullban / Preview bank exposes the ten authored programs. To convert a personal ALL DATA dump, run `python3 import_bank.py MyDump.syx MyBank.m1b` and copy the result to your own author folder. Keep the same set of files for saved projects since host automation addresses bank positions.

## Build and tests

Run `sh build.sh` with Python 3, Rust, the x86_64-unknown-linux-gnu target and Zig 0.14.1. The source ships with vendored Rust crates. The build extracts the relevant DSP sections from the pinned Fullban source using adapt.py. Regenerate panel artwork with `python3 graphics.py`, Pillow and ImageMagick. The shared [CreativeCave installer](https://github.com/photogeen/creativecave-plugins) supplies the host integration.

On macOS run `sh test-mac.sh --all --silent` without ROMs, or `sh test-mac.sh --all` with a full set. The VST3 probe checks labels, parameter state, finite stereo samples and four sample rates. The engine runs at 31,250 Hz with Fullban’s 16-tap resampler adapted to the requested host rate.

The NI scanner accepted the plug-in on Maschine+. Offline testing covered all 410 slots with the base files and Plus+1 installed. All 200 board slots produced audio. The factory Wait program needs a longer note than the short test uses. PANEL navigation was tested in simulation. The output has not been compared against a physical Plus+1 board.

## Credits and licensing

Thank you to [Fullban (Christopher Fuller)](https://github.com/fullbann/mpc-vst-m-one/tree/8eebce7d774401663628fd0fc2fdc566172a612f) for the MPC original, ROM reader, macro and FX logic, keyboard photograph, screen design and original Preview bank, and to Michi71 for PicoFaceM1, the ROM extraction tools and effects research. The pinned engine revision is recorded in [UPSTREAM_COMMIT](upstream/m1/UPSTREAM_COMMIT).

[GPL-3.0-or-later](LICENSE), with individual source notices preserved. [VST3 bindings](VST3-RS-LICENSE) · [Barlow font](artwork/OFL.txt) · [shared PANEL notices](https://github.com/photogeen/creativecave-plugins/blob/main/panel/LICENSE.txt). CreativeCave adapted the VST3 interface, bank handling, kit selection, host-rate conversion and controls. The images show the rendered Maschine+ layout. Independent community project.
