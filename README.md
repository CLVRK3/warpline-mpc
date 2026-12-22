# Warpline for MPC (by CLVRKE)

The **Vital** spectral-warping wavetable synth engine, running as a plugin on MPC standalone, built with the MPC Plugin SDK.
It runs Vital's real engine, not a copy of it: the same oscillators, warps, filters, envelopes, LFOs, modulation matrix
and effects. It plays **.vital patches**. Vital's GUI is not included because the MPC has no plugin windows. Instead, 84 key controls are
spread over six custom-designed MPC pages that match the 16 Q-Links.

Designed for the **MPC Live III / MPC XL** (64-bit). It also builds for the 32-bit MPCs, but those CPUs are much slower, so expect only light patches and a few voices there.

![Warpline on the MPC](docs/screenshots/warpline.png)

**New in 1.6.0:** **MPE**. Turn it on with the **MPE** button on F6 PATCH and each note gets its own pitch bend, pressure and
slide from an MPE controller (the MPC Live III's pads send per-note pressure; per-note slide and bend need a future MPC
update). Every factory patch now
moves OSC 1 through its wavetable with slide. Built with MPC Plugin SDK 1.2: Warpline gets its own tile in Sounds mode and its
own Track Edit icon, the Q-Link outlines no longer show through the panels, and the screen is redrawn less often. The MPC's
preset menu has the factory patches in folders, by type and by genre.

**New in 1.5.0:** load any WAV on your SD card into an oscillator (**BROWSE SD CARD** in the TABLES menus); samples are
imported by pitch, one real cycle per frame, with smooth loops. 140 new patches for house, DnB / jungle, UK garage and breakcore
(659 in all), and a **Breakcore** genre in the GENRE menu. A **BIG** button next to the Warpline name switches every page to a
larger layout, one section at a time. Tap a header chip again to close its panel, and tap TYPE or PATCH again to close the
browser. Every CLOSE button is now red so it stands out. The skin needs about 30 % less memory.

**New in 1.4.0:** **CHORD** mode (one pad plays a whole chord, 13 chord types and 5 voicings, also into the arp), a **RANDOM**
patch button, a CPU mark on every factory patch with a **LIGHT** list filter for older MPCs, the patch's own **macro names** on the
macro knobs, **your own WAV wavetables** in the TABLES menus, pad pressure that opens the filter on every factory patch, and an
**ENGINE THREAD** (on by default) that runs the synth on its own CPU core, off MPC's audio thread. Chords can also be **strummed**.

**New in 1.3.0:** 125 UK garage, drum and bass and 90s jungle patches, and a harder, bigger rage set with supersaw chords,
sub and coin layers (159 new patches, 519 in all). The GENRE menu gains UK Garage and DnB / Jungle. Lighter on the CPU: Warpline
stops running its engine after about a second of silence, so a loaded instance that is not playing costs almost nothing, and on
32-bit MPCs a new instance starts at 6 voices. An open menu no longer shows the orange Q-Link focus box through it.

**New in 1.2.0:** a wavetable picker on each oscillator (Basic Shapes, Sine, Triangle, Saw, Square, PWM, Harmonics, Formant and Sync
tables, or the patch's own), generative CHANCE / DEJA VU / LOOP controls on the arpeggiator, and two random mod sources, GEN 1 and GEN 2.
Init now starts on Basic Shapes, so WT POS sweeps sine to saw. Also: a big tap-to-pick menu for the tables, a USER tag and filter for your
own patches in the lists, a GENRE menu for the lists, and 60 new factory patches (rage / dark trap, EDM and R&B).

**New in 1.1.0:** an arpeggiator with a 16-step pattern, the GRAINZ granular effect, a 16-slot mod matrix with four LFOs of its
own, preset search, favourites, outlined list rows, and lists you can scroll by dragging. Each of the three new sections has a chip in the header that shows
its state and opens its panel.

**Download:** the [Releases](https://github.com/CLVRK3/warpline-mpc/releases) page, or install it from the
[Open MPC catalog](https://open-mpc.github.io/) with the OpenMPC Plugin Manager.

## Support Warpline
Warpline is free and open source, and it always will be. If it has become part of your music and you'd like to support
its development, you can buy me a coffee on **[Ko-fi](https://ko-fi.com/clvrke)**. Tips are entirely optional and
help cover the time and tools that go into each update. Thank you! Bug reports and ideas (GitHub issues or Reddit) help
just as much.

## Install a release
Download from the [Releases](https://github.com/CLVRK3/warpline-mpc/releases) page:
- **MPC OS 3.10.1 and later (any MPC):** `warpline-X.Y.Z-mpc.zip`. Unzip it, copy the folder **`CLVRKE - VST - Warpline`** into
  **`VST2 Plugins`** at the root of a USB drive, SD card or the internal drive, and turn on **Preferences → Enhancements (Beta) →
  External Plugin Support**. `INSTALL.txt` inside has the steps.
- **Open MPC Plugin Manager / older firmware:** `Warpline-X.Y.Z-mpc-aarch64.zip` (MPC Live III / MPC XL) or
  `Warpline-X.Y.Z-mpc-armv7.zip` (older Gen1 MPCs), each with its own `INSTALL.md`; or install Warpline from the
  [Open MPC catalog](https://open-mpc.github.io/).

The 659 factory patches are included in the plugin folder. To add your own patches or banks, see
[Installing preset banks](#installing-preset-banks-vitalbank-and-vital) below.

## Build and install from source
1. Double-click **`BUILD.bat`** in this folder. It runs `python tools\build.py "plugins\Warpline"` and then packages the result.
   Since 1.6 it needs MPC Plugin SDK 1.2 or later. It first runs `tools\patch_sdk_build.py`, which adds `build-extra.json`
   support (the Vital engine's include folders) to the SDK's `tools\build.py`; the official SDK has no such setting.
   The engine is large, so the first build takes a few minutes per target.
   Output: `plugins\Warpline\build\CLVRKE - VST - Warpline\`, zip in `plugins\Warpline\dist\`.
2. Copy the folder **`CLVRKE - VST - Warpline`** into **`VST2 Plugins`** at the root of a USB drive or SD card.
3. On the MPC (MPC OS 3.10.1 or later), go to **Preferences → Enhancements (Beta)** and turn on **Enable Enhancements** and **External Plugin Support**.
   Restart the MPC so it rescans plugins, then load **Warpline** on a plugin track.

## Your own .vital patches
Put `.vital` files in a folder called **`Warpline/Patches`** at the root of the **same drive** as the `VST2 Plugins` folder
(subfolders are fine). Restart the plugin, and they appear after the factory patches, each with a two-letter type code (see below), in the **Patch** control
and Warpline's own lists (since 1.6 the MPC's preset menu lists the factory patches only, in folders; see "MPC preset menu"). Installed with the release installer or the Plugin Manager? See
[Installing preset banks](#installing-preset-banks-vitalbank-and-vital) for where the folder goes.

- Wavetables, LFO shapes, the modulation matrix, macros, effects and tuning stored in the patch are all loaded.
- The patch is saved inside your MPC project, so the project still sounds right if the file is removed later.
- **Status** (PATCH page) shows `OK`, or `n adj` when CPU limits changed something (for example unison 16 → 8). `Error` means the file could not be read.
- Vital's factory presets are not open source and are not included, but your own patches and any packs you own will load.
- Loading takes about 0.05–0.9 s. The plugin goes silent for that moment, just as Vital does.

## Screen (custom skin) and pages
The screen is a hand-built skin in the style of the original mockup: dark panels, colour-coded sections (mint, blue and amber
for oscillators 1-3, pink and violet for the filters), 3D wavetable displays, live filter curves and the MPC's own touch envelope
editors. Every page has four panels side by side, one per column of Q-Links. The patch bar (with ‹ › arrows and load status) is at
the top of every page.

| Page | Top row (Q-Link columns, left to right) | Bottom |
|---|---|---|
| **F1 MAIN** | Osc 1, Osc 2, Osc 3: WT pos, unison, detune, level · Filter 1: cutoff, reso, drive, blend | Amp / Env 2 / Env 3 envelopes · Macros 1-4 |
| **F2 OSC** | Osc 1-3: transpose, fine, warp, morph (+ warp mode) · Osc 1-3 and noise/sample on/off | Levels, unison, detune and WT pos of all three |
| **F3 FILTER** | Filter 1 model/style/keytrack/mix · Filter 2 cutoff/reso/drive/blend · Filter 2 model/style/keytrack/mix · F1/F2 on, glide, legato | Filter 1 tone · Env 2 |
| **F4 ENV/MAC** | Env 1 (amp), Env 2, Env 3: A, D, S, R with live envelope editors · Macros 1-4 | How the envelopes and macros work |
| **F5 FX** | Distortion · Delay · Reverb · Chorus and phaser | Signal chain |
| **F6 PATCH** | Patch browser (data wheel, Q-Link 1 or arrows), load status, Quality, Volume, Max Voices, Max Unison | Where your own patches go |

The wavetable displays show where WT POS is in the table (the lit frame moves). They are a stylised view, not the patch's real
wavetable, because a skin cannot draw a table that is loaded at run time. The filter curves follow cutoff and change shape
with the filter model.

Rebuild the skin after changing parameters: `python tools_build_skin.py` (needs Pillow and numpy and `build/params.json` from a build).
`python tools_preview_skin.py <state.json> <folder>` renders PNG previews of every page.

## CPU and memory: the "stripped down" part
- **Quality: Eco** (default) runs the engine without oversampling. **High** allows the patch's 2× oversampling, which sounds cleaner and uses about twice the CPU.
- **Max Voices** (default 8, or 6 on 32-bit MPCs since 1.3; at most 16) and **Max Unison** (default 8, Vital allows 16) cap a patch's
  polyphony and unison. If the MPC struggles, lower **Max Voices** first: voices (and the FX) are what cost CPU, unison costs little.
  Patches with long releases, like pads played through the arp, keep many voices sounding at once.
- **Engine thread (1.4):** PATCH page, **ENGINE THREAD: ON** renders the synth on a thread of its own, on another CPU core,
  instead of on MPC's audio thread. Warpline then costs MPC's audio engine almost nothing, at the price of 256 samples (about
  6 ms) of extra latency. If the engine thread runs late, those samples play as silence and the latency grows a little; it is logged
  to the system log (`Warpline: engine thread late ...`). On by default (it lowered MPC's CPU load a lot on a Live III); turn it off
  if you need the lowest latency, for example when playing pads live with a very short attack.
- **Light patches (1.4):** the browser's **SHOW: LIGHT** lists the factory patches that use the least CPU.
- **Idle (1.3):** after about a second of silence with no notes sounding, the engine is not run until the next note, so an
  instance that is loaded but not playing uses almost no CPU.
- The engine is compiled with 16 voices at most (desktop Vital has 32), which brings memory down to about 85 MB per instance.
- Measured on a desktop core with 150 real-world .vital patches, 4 notes held: median 5.5 %, heaviest 15 % (factory patches: median 5 %, heaviest 14 %).
  The MPC's ARM cores are several times slower, so check heavy patches on the hardware.

## Sound types: the two-letter codes
Every patch name starts with a two-letter code for its type, so lists sort and read by type:

| Code | Type | Code | Type | Code | Type |
|---|---|---|---|---|---|
| **AR** | Arp | **FX** | FX | **PL** | Pluck |
| **BS** | Bass | **KY** | Keys | **RH** | Rhodes |
| **BL** | Bell | **LD** | Lead | **ST** | Strings |
| **BR** | Brass | **PD** | Pad | **VX** | Vocal |
| **DY** | Dreamy | **PC** | Perc | **SY** | Other |

- **Factory patches** have the code in their file name, and new ones get it automatically: `tools/make_factory.cpp` adds it from the patch's style.
- **Your own .vital files** get a code when the list is built. If the file name already starts with a code (`LD My Lead.vital`), that one is used.
  Otherwise Warpline looks for the label preset packs put in their names (`BA Hastings`, `Pack Name - PD Lifeline`, `FR2 - PLK - Fuhu`,
  `GS_BASS_Free_Chewer`, `Keys - Riot`, `SEQ`, `SFX`, `DRN` and so on) and shows the name without the pack prefix (`PD Lifeline`). Next it uses the
  patch's Vital style (Bass, Lead, Keys, Pad, Percussion, Sequence, SFX), then keywords in the file or folder name
  (pad, pluck, bass, rhodes, bell, choir and so on). If none of those match, it uses **SY**. Rename a file with a code to override the guess.
- Up to 1000 of your own patches are listed (1.4; was 6000 in total), after Init and the factory set. Names show up to 24
  characters. The PATCH boxes always show the playing patch's name; MPC's own list of names (the data wheel steps through it)
  picks up newly added patches of yours after the next MPC restart.
- The list (Patch control and Warpline's lists) is sorted by type, then name: factory patches first, then yours.

**Filtering:** the **TYPE** box in the patch bar (on every page) and the TYPE FILTER box on the PATCH page choose a type. Picking one jumps to that
type's first patch, and from then on the ‹ › arrows step only through that type and wrap around. **ALL** steps through everything.
The data wheel and Q-Link 1 on the Patch control still go through the whole list.

## MPC preset menu (1.6)
The MPC's own **PRESET** menu (Main mode, under the plugin's name) lists the factory patches in folders, like the MPC's own
instruments: **Type** (Arp, Bass, Bell, ... Vocal) and **Genre** (Trap & Rage, House & Techno, DnB & Jungle, UK Garage,
Breakcore and the rest). A patch is in its type folder and in each of its genres' folders. Picking one loads that patch
just as tapping it in Warpline's list does: arp, GRAINZ, MPE and your other settings stay as they are. **Init** is first.
- They are MPC preset files (`Presets/*.xpl` in the plugin folder, made by `tools/make_presets.py`, a few hundred bytes
  each: a reference to the patch, not a copy). Names have no hyphens ("2 Step", not "2-Step"): the MPC splits file names
  at them.
- Until 1.5 the menu was one flat list of every patch (VST programs). The SDK says to ship one or the other, so 1.6 has no
  programs. Old projects are not affected: they save Warpline's whole state.
- Your own patches are not in this menu; pick them in Warpline. Presets you save from the MPC menu go in the MPC's User bank
  and keep the whole patch.

## MPE (1.6)
Warpline is an MPE instrument (it shows the MPE badge in the MPC's browser). Tap **MPE** on F6 PATCH (next to RANDOM; its lamp
is lit while MPE is on) for the MPE page: **MPE ON**, Lower / Upper zone, note channels (1-15), pitch bend range (tap
1, 2, 3, 7, 12, 24, 48 or 96 semitones, or turn Q-Link 4 for any value; 48 by default), the **PRESS** and **SLIDE**
switches and the two LOCKs. **BACK** returns to PATCH.
- **What sends MPE:** an MPE controller (USB MIDI) works today. The MPC Live III's pads do not yet: on MPC 3.11 they send
  ordinary notes on channel 1 with per-note pressure to plugin tracks, and there is no setting to turn MPE on for a plugin
  track (tested 2026-12-17). Per-note pressure works anyway (see Pad pressure); slide and per-note bend follow once the
  MPC sends MPE, with no Warpline update needed.
- The MPE INPUT box on the MPE page (and the MACROS box on MAIN) shows `CH3 P40 S55`: the last note's channel, its press and
  slide. If CH stays 1, the MPC is not sending MPE.
- With MPE on, each note's own pitch bend, pressure and slide (CC 74) move only that note; the master channel's move every
  note. Press is Vital's aftertouch source (every factory patch opens its filter with it), Slide is Vital's slide source (every
  factory patch moves OSC 1 through its wavetable with it). Your own .vital patches use aftertouch and slide as they were made.
- With MPE off, everything works as in 1.5: pitch bend, pressure and CC 74 reach every note as before.
- **Param Lock** keeps the MPE settings when you load a project or preset (the MIDI Settings and the Press / Slide switches
  each have their own lock). Turning MPE on from the MPC's MPE preferences turns the MIDI Settings lock on.
- The MPE page is not in the BIG layout: switch BIG off to reach it.

## Pad pressure (1.4)
Every factory patch opens its filter with pad pressure (aftertouch, polyphonic or channel), on top of the TONE macro. Warpline
passes polyphonic pressure to each note, and to every note of a chord in CHORD mode. Your own patches use pressure however
their maker routed it. The MACROS box on F1 MAIN shows **PRESSURE n%** as pressure comes in, so you can see whether your MPC
sends it: if it stays at 0%, check the pads' aftertouch setting in MPC's preferences, and press harder after the hit (MPC
pads only send pressure past a threshold).

## Velocity

Every patch responds to how hard you hit the pads or keys. **VELOCITY** on the PATCH page (Vital's "velocity track") sets how much
softer a soft note plays: 0% = every note the same level, 100% = level follows velocity fully, below 0% = soft notes louder.
It is saved with the patch and the project, and works on your own .vital files too (most of them come in at 0%).

Factory patches are set by type: Rhodes 75%, Perc 70%, Keys 65%, Plucks and Bells 60%, Brass 50%, Bass and Strings 40%,
Leads and Vocals 35%, Arps 30%, Pads and Dreamy 25%, FX 10%. Keys, plucks, bells, brass, strings, basses and leads also get a
little brighter the harder you play (velocity opens filter 1; a medium hit sounds as before). Played instruments (keys, plucks,
bells, perc, Rhodes) have the compressor off, because it would even the levels out again; organs keep theirs.

## Live View (beta)

**LIVE VIEW** on the PATCH page makes the wavetable and filter pictures follow LFOs, envelopes, velocity and macros while
notes play (about 12 updates a second), instead of only the knob positions. It is off by default. The live pictures run on
display-only parameters that cannot be automated, so recording automation never picks them up. If the pictures stutter or
the screen feels slow on your MPC, switch it off.

## Macros
The four macro knobs (on F1 MAIN and F4 ENV/MAC) are captioned with the loaded patch's own macro names (1.4), so a .vital patch
whose maker named them "Cutoff" or "Wobble" shows those names. Factory patches use TONE, MOTION, GRIT and SPACE. Unnamed macros
show MACRO 1-4.

## BIG layout
Tap **BIG** (next to the Warpline name) to switch to larger controls. Each page then shows one section at a time with
bigger knobs, values and boxes; the row of tabs under the header picks the section (on F1 MAIN: OSC 1, OSC 2, OSC 3,
FILTER 1, MACROS). The Q-Links control the same knobs as in the normal layout. Tap **BIG** again to go back.

## Header chips: ARP, GRAINZ, MOD
The three chips at the top of every page show what each section is doing (for example `UP/DN 1/8`, `MIX 50%`, `3 SLOTS`).
Tap a chip to open its full-screen panel. To go back, tap the red **CLOSE** button or tap the same chip again (while its panel is open
the chip has a red outline and a red ✕). Only one panel (or the browser) is open at a time. The browser works the same way: tap TYPE or
PATCH to open it, and tap either again or **CLOSE** to go back.

### Arpeggiator (ARP)
![The arpeggiator](docs/screenshots/warpline-arp.png)

- **ON** and **LATCH** (keeps playing after you let go; a new chord replaces the old one).
- **Mode:** Up, Down, Up/Down, Down/Up, Random, As played, Chord (all held notes on every step).
- **Rate** 1/4 to 1/32, with dotted and triplet values. **Octaves** 1-4, **Gate**, **Swing**, **Accent** (how much louder an accented step is) and **Length** (1-16 steps).
- **Step pattern:** 16 steps. Tap a step to change it: On > Accent > Tie (holds the note into the next step) > Off. The bar after the last step shows the length, and a marker
  under the steps shows the one that is playing.
- With the MPC's sequencer playing, the steps lock to the song position. Otherwise they start on the first note you play.
- **Generate (1.2):** **CHANCE** is how likely each On/Accent step is to play (100% = always). **DEJA VU** decides whether the dice
  are new or remembered: at 0% every step rolls new dice, at 50% the last **LOOP** steps (1-16) repeat exactly, and above 50%
  the same dice come back in a shuffled order. In Random mode the dice also pick the notes, so DEJA VU 50% turns it into a
  repeating random melody.
- The arp plays Warpline's own voices. MPC doesn't pass plugin MIDI on, so it can't drive other tracks.
- **CHORD (1.4):** at the top of the ARP panel. Every note you play becomes a chord: Major, Minor, Sus2, Sus4, 7th, Maj7, Min7,
  Min9, Maj9, Add9, Power, Dim or Octave, built up from the note you play. The second box is the voicing: **Close**, **Inv 1** and
  **Inv 2** (inversions), **Drop 2** (the second-highest note an octave down) and **Spread** (a bass note an octave below, and every
  other note up an octave). It works with the arp off too; with the arp on, the arp plays the chord's notes. The ARP chip in the
  header shows the chord while the arp is off. Chord and voicing are saved with the project and can be automated.
- **STRUM (1.4):** under the chord boxes. 0-250 ms between one chord note and the next, like a strummed guitar: **Up** plays
  low to high, **Down** high to low, **Alt** changes direction every chord. Let go before the strum is done and the notes still
  to come don't play.
- MPC records the pad you played, not the chord: the piano roll shows one note per chord, and Warpline builds the chord again on
  playback (a plugin can't write notes into MPC's sequence). If you want every chord note in the piano roll, use MPC's own
  Chords / Progressions pad mode with CHORD off, or record with CHORD on and later edit the single notes.

### GRAINZ (granular effect)
![GRAINZ](docs/screenshots/warpline-grainz.png)

GRAINZ is a granular effect on Warpline's output. It keeps the last 1.5 seconds of sound and plays it back as up to 40 overlapping grains.
- **GRAIN:** grain length (10-500 ms). **SCATTER:** how randomly grains are placed in time. **SPACE:** diffusion (a smeared, roomy tail). **MIX:** dry/wet.
  Drag across a column, or select it and turn the data wheel. The pictures change with the value.
- **Detail:** density (grains per second), position (how far back grains start), pitch (±24 semitones), pitch random, stereo spread, reverse
  (chance that a grain plays backwards), feedback, and **SYNC** (grains on 1/4 to 1/16T instead of the density knob).
- **FREEZE** holds the buffer, so the grains keep playing what is already in it.

![GRAINZ in STRETCH mode](docs/screenshots/warpline-grainz-stretch.png)

**Engines.** The buttons along the top choose how GRAINZ works:
- **GRAINZ:** Warpline's own grain cloud, as described above.
- **PARTICLE, STRETCH, LOOP and SPECTRAL:** texture modes, built on Emilie Gillet's open-source granular processor (MIT licence, see
  `third_party/mutable`). They work on about the last second of sound. In these modes the columns are titled
  **SIZE / DENSITY / REVERB / MIX**, and a **TEXTURE** knob takes the place of density in the detail row. A line under DETAIL says what
  each control does in the chosen mode:
  - **PARTICLE:** grains. DENSITY in the centre = few grains, to the left = regular, to the right = random. TEXTURE = grain shape, and
    diffusion at the top of its range.
  - **STRETCH:** time stretch and pitch shift. SIZE = window size, DENSITY = diffusion, TEXTURE = filter (low-pass to the left, high-pass
    to the right).
  - **LOOP:** a looping delay. POSITION = delay time, FREEZE turns it into a loop, SIZE = loop length, TEXTURE = filter.
  - **SPECTRAL:** spectral processing. SIZE = warp, DENSITY = how often the spectrum refreshes (and phase blur), TEXTURE = quantise.
  - **In every texture mode:** PITCH, SPREAD, FEEDBACK and FREEZE work as their names say. SYNC sends a trigger on each beat line
    (in PARTICLE, a trigger fires a grain). The processor runs at its own 32 kHz, so the wet sound is band-limited to about 14 kHz.
    The dry sound isn't affected.

### Mod matrix (MOD)
![The mod matrix](docs/screenshots/warpline-mod.png)

- **16 slots** on two pages (1-8, 9-16). Each slot has a source, a destination and an amount (-100 to +100 %).
- **Sources:** Env 1-3, the matrix's LFO 1-4, velocity, mod wheel, aftertouch, random (a new value per note), macros 1-4, and
  **Gen 1 / Gen 2** (1.2, see below).
- **Destinations:** wavetable position, level, detune, warp, morph, pitch and pan of each oscillator, cutoff, reso, drive, blend and mix of both filters,
  distortion, chorus, phaser, delay and reverb amounts, the matrix LFO rates, and volume.
- **LFOs page:** shape (sine, triangle, saw up, saw down, square), sync (seconds, tempo, dotted, triplets, keytrack), tempo, mode (trigger, sync, envelope ...)
  and rate (used when sync is set to Seconds).
- **GEN page (1.2):** two random sources that pick a new value on every step of **RATE** (1/4 to 1/32, locked to the sequencer
  when it plays). **SPREAD** sets how wide the values fall (narrow around the middle, even, or out at the extremes), **BIAS**
  leans them low or high, **STEPS** goes from smooth glides (0%) to hard jumps (100%). **DEJA VU** and **LENGTH** work like the
  arp's: 50% repeats the last LENGTH values as a loop. Both meters show the current values. Gen 1 and Gen 2 share the settings
  but roll their own values. They are Warpline's own, so a patch saved from Warpline leaves those slots out of the .vital file.
- The matrix comes on top of the patch's own modulation and stays the same when you change patches. Inside the engine, its LFOs are Vital's LFO 5-8.
  While a slot uses one of them, that LFO follows the matrix. When no slot uses it, it goes back to what the patch set.

## Wavetable picker (1.2)
Tap the box next to an OSC title: a full-screen menu opens with ten big tiles, each with its name and a picture of the wave.
Tap one to use it; the menu closes. CLOSE leaves it as it was. The tables:
- **Patch:** the table the patch brought (the default for every patch you load).
- **Basic Shapes:** sine, rounded sine, triangle, square, pulse and saw along WT POS.
- **Sine, Triangle, Saw, Square:** single waves (WT POS does nothing).
- **PWM:** a pulse that narrows from 50% to 4% along WT POS. **Harmonics:** adds partials one by one, sine to a bright saw.
  **Formant:** a vowel sweep A-E-I-O-U. **Sync:** a hard-synced saw, 1x to 7x.

**Your own wavetables (1.4):** put WAV files in `<drive>/Warpline/Wavetables` (sub-folders are fine, up to 64 files) and restart
MPC. In each TABLES menu, the **YOUR WAVS** arrows at the top step through them; the name of the picked table shows between them.
Serum-style wavetables work as they are: back-to-back cycles of 2048 samples (the `clm` marker in the file, if there is one, gives
the cycle length), up to 256 frames, any bit depth, mono or stereo (the left channel is used). A file under 4096 samples is read as
one single cycle. Any other sound, like a sample, becomes a table too (since 1.5): if it has a clear pitch (a vocal, an
instrument, a synth note) each frame is one real cycle of it, found by its pitch, so it keeps its character; otherwise (drums,
noise) it is cut into 2048-sample slices. Either way the cycles are cross-faded where they loop, so there is no click or buzz,
and WT POS moves through the sound. The picture above the oscillator shows YOUR WAV for your own tables (since 1.5).

**Any WAV on your card (since 1.5):** tap **BROWSE SD CARD** in a TABLES menu. It opens on the drive Warpline is on; tap a
folder to open it, **BACK** to go up (as far as the list of drives, so you can switch to a USB stick or the internal drive),
**PREV** / **NEXT** to page through a long folder, and a WAV to load it into that oscillator. The menu stays open so you can try
one after another; **NOW** at the top shows what the oscillator plays. A WAV can be up to 16 MB. Up to 64 WAVs per session
(the Wavetables folder counts towards it); reload the plugin to start again. An oscillator playing your own WAV shows a
**YOUR WAV** picture. **WAV BARS** (in the SD card menu, experimental) draws the WAV's real shape at the current WT POS as
bars instead (MAIN and OSC pages, and BIG). Projects remember each oscillator's WAV by its file,
so keep the files where they are (since 1.5 this also holds for the Wavetables folder: adding files no longer
moves a pick).

The picture above the knobs follows the pick. Loading another patch puts all three back to Patch, except **Init**, which starts
OSC 1 on Basic Shapes. Picks are saved with the project. Saving a patch from Warpline stores the picked table in it. The tables
are generated by Warpline (no samples) and take a moment to build, so the sound pauses briefly when you pick one.

## Patch browser and list

![The patch browser](docs/screenshots/warpline-browser.png)

![The PATCH page with its list](docs/screenshots/warpline-patch.png)

- **Browser:** tap **TYPE** or **PATCH** in the bar at the top of any page. A full-screen browser opens with types on the left
  (tap one to filter), patches in the middle and search on the right. Each patch sits in its own rounded outline, and the playing patch's
  row is filled. Tap **CLOSE** to go back to the page.
- **Scrolling:** drag the list up or down, or use the bar on its right. With **LIST TOUCH: DRAG**, a quick tap on a row loads that patch.
  If tapping picks the wrong row on your MPC, switch to **TAP**: dragging the list then stops, and each row works as a plain button.
- **Search:** type on the on-screen keyboard (A-Z, SPACE, DEL, CLR). The list shows the patches whose names contain the text,
  inside the chosen type. The arrows also step through those patches only.
- **Favourites:** tap the **star** next to the patch name in the header to add or remove the patch. In the browser,
  **SHOW: FAVS** lists only those. Favourites are saved to `<drive>/Warpline/Favourites.txt` (one patch file name per
  line), so they survive updates and work in every project.
- **Genre (1.2):** tap **GENRE** (at the top of the browser, or next to TYPE on the PATCH page) for a menu of big tiles: All,
  Trap / Rage, Hip-Hop, R&B / Soul, EDM, House / Techno, Pop, Synthwave / Retro, Ambient / Cinematic, Lo-Fi / Chill, UK Garage
  and DnB / Jungle (the last two since 1.3) and Breakcore (since 1.5). Opened from the browser, the menu goes back to the
  browser when you pick or close it. A pick
  filters the lists and the arrows, together with TYPE, search and SHOW. A patch can be in several genres. To give your own
  patches genres, make `<drive>/Warpline/Genres.txt` with one line per patch: `<file name>|<genre>,<genre>`, for example
  `My Bass.vital|Trap / Rage,Hip-Hop` (the genre names as above, any capitals). Patches without a line only show under All.
- **Your own patches:** rows holding a patch from `<drive>/Warpline/Patches` carry a purple **USER** tag, and **SHOW: USER**
  lists only those (1.2).
- **CPU marks (1.4):** each factory patch has a small meter at the end of its row: one green bar = light, two amber = medium,
  three red = heavy, measured against the other factory patches. **SHOW: LIGHT** lists only the light ones, the best place to
  start on a 32-bit MPC. Your own patches are not rated.
- **RANDOM (1.4):** in the browser and on the PATCH page. Loads a random patch from the list as it is filtered right now (TYPE,
  GENRE, SHOW and search), never the one already playing.
- **PATCH page list:** the same list, nine rows at a time, with its own scroll bar and DRAG/TAP switch.
- The MPC's own double-tap menus show plugin lists without any text, so Warpline does not use them. The arrows, the data wheel
  on the big PATCH box, Q-Link 1 and the MPC's preset menu (1.6: in folders by type and by genre) also change patches.

## Factory patches (659)
Init plus 659 patches in 14 types (at least 10 of each). They use about 135 different wavetables from more than 50 wavetable families, 7 of
Vital's 8 filter models, mono/legato and poly voicing, oscillator warps, spectral morphs, and tempo-synced LFOs, gates and random modulation.

**New in 1.5:** 140 patches. **House / techno** (36: deep house and dub techno chords, 90s piano house, organ
stabs, jackin', rumble, disco octave and donk basses, 303-style acid lines, Detroit strings, plucks, bleeps, vox chops),
**DnB / jungle** (36: neurofunk and halftime basses, rolling reeses, subs, liquid keys, pads and choirs, amen-era rave and
organ stabs, ragga lead, soundboy siren, rewind FX), **UK garage** (32: Niche and 4x4 organ basses, bassline wobbles and
talkers, glide subs, Rhodes, organ and brass stabs, vowel chops, pads, leads, riser) and **breakcore** (36: gabber and speedcore kicks,
crushed snare and glitch hits, bitcrushed and downsampled basses, a stutter sub, screaming FM, chiptune, hoover and glitch-stutter leads,
rave and orchestra stabs, sad strings, broken music box, tape pads, noise and meltdown FX). Breakcore is a new genre; it also
lists the older hoovers, rave stabs and glitch patches.

**New in 1.3:** 125 patches for **UK garage** (50: organ basses, glide subs, speed garage and bassline wobbles,
M1-style piano and organ stabs, vocal chops, pads, plucks and leads), **drum and bass** (50: reeses, neuro and jump-up
basses, subs, liquid pads and keys, rave stabs, FX) and **90s jungle** (25: subs, hoovers, rave stabs and pianos, pads, dub
siren, ragga horn), with their own genres in the GENRE menu. And the rage set reworked and grown to 54: wide detuned supersaws through soft clipping and OTT-style
multiband compression, a clean sine sub two octaves down under the leads and chords, and on some a "coins" layer (noise
through a ringing comb filter, chopped and re-pitched every 1/32). Eight **supersaw chord** patches (Rage Supersaw, Opium,
Hyper Detune, Rage Gate, Bitcrush, Cloud Rage, Coin Rain, Sub Quake, Vault Chords and more), punchy leads and plucks with a
quick pitch and filter hit, and punk, hyper and melodic styles (Vamp Organ, Chaos Screech, Gated Hyper Saw, Wavy Saw Lead,
Dreamy Rage Pluck, Slime Reese Bass). The leads are polyphonic, so they play chords too; on big chords keep Quality on Eco.

**New in 1.2:** 60 patches in three styles, five of each sound: **rage / dark trap** (bells, 808s, leads, dark pads: Rage Bell,
Tonka Chime, Lux Toll, Ice Toll, Wraith Bell; Rage 808, Clip 808, Fold 808, Sub Knock 808, Growl 808; Rage Saw Lead, Siren Wail,
Dive Lead, Fuzz Synth Lead, Hyper Glide Lead; Dark Choir, Void Organ, Ghost Strings, Haze Vox Pad, Night Swell), **EDM** (leads,
basses, plucks, pads) and **R&B** (Rhodes, pads, leads, basses). The 808s glide in mono with a pitch knock; many use the
wavetable picker's built-in tables.

- **Arp (17):** AR 2-Step Arp, AR Acid Arp, AR Crystal Steps, AR Dark Pulse Seq, AR Gated Choir, AR Gated Saws, AR Harp Cascade, AR Morph Steps, AR Ping Pong Bells, AR Pulse Train, AR Random Blips, AR Retro Arcade, AR Saw Sequence, AR Seq Bubbles, AR Sidechain Stabs, AR Trance Gate Pad, AR Triplet Motion
- **Bass (99):** BS 2-Step Organ Bass, BS 2-Step Sub, BS 808 Glide, BS Acid Line, BS Bassline Bounce, BS Bassline Wobble, BS Bit Bass, BS Bounce Bass, BS Bouncing Jungle Sub, BS Bumpy Organ Bass, BS Classic Reese, BS Clip 808, BS CZ Resonance Bass, BS Dark Reese, BS Deep House Organ Bass, BS Deep Sub Glide, BS Detuned Square Bass, BS Diode Bite, BS DnB Sine Sub, BS Dub Jungle Sub, BS Dub Organ Bass, BS Dub Wobble, BS Dubstep Yoi, BS Electro Reese, BS Fat Unison Bass, BS FM Growl, BS Foghorn Bass, BS Fold 808, BS Foldback Bass, BS Formant Growler, BS Formant Wobble, BS Formant Yoi Bass, BS Funk Synth Bass, BS Garage Organ Bass, BS Garage Sine Sub, BS Grimy Reese, BS Grinder Bass, BS Growl 808, BS Halftime Reese, BS Halftime Sub, BS Hoover Wub, BS House Pluck Bass, BS Jump Up Wub, BS Jungle 808 Sub, BS Late Night Organ Bass, BS Liquid Reese, BS Liquid Sine Sub, BS Liquid Sub, BS M1 Organ Bass, BS Metal Neuro, BS Moog Thump, BS Neo Soul Sub, BS Neuro Grind, BS Neuro Growl, BS Neuro Reese, BS Phased Reese, BS Pitch Drop Sub, BS Plaits Thump, BS Pluck Bass, BS Pressure Sub, BS Rage 808, BS Ragga Sub, BS Reese Jungle 95, BS Reese Pressure, BS Riddim Growl, BS Robot Neuro, BS Rolling DnB Sub, BS Rolling Jungle Sub, BS Rolling Reese, BS Rolling Sub, BS Round Moog Bass, BS Rubber Sub, BS Saw Stack Bass, BS Shuffle Organ Bass, BS Skippy Organ Bass, BS Slap Synth Bass, BS Slime Reese Bass, BS Smeared Reese, BS Smooth Sub, BS Snarl Reese, BS Speed Garage Hoover, BS Speed Garage Reese, BS Square Wob Bass, BS Squelch 303, BS Steppy Sub, BS Sub Knock 808, BS Sub Pressure, BS Sync Snarl, BS Talking Bass, BS Talking Bassline, BS Talking Neuro, BS Tearout Saw Bass, BS Tech Reese, BS Warehouse Organ Bass, BS Warm Sub Thump, BS Wide Reese, BS Wobble Classic, BS Wobble Organ Bass, BS Wonky Bassline
- **Bell (23):** BL Bowl Resonance, BL Church Bell, BL Crystal Bell, BL FM Bell Pad, BL Gamelan, BL Garage Bell, BL Glass Chimes, BL Glockenspiel, BL Ice Toll, BL Liquid Bell, BL Lux Toll, BL Marimba Wood, BL Metallic Ring, BL Music Box, BL Rage Bell, BL Steel Drum, BL Tonka Chime, BL Toy Piano, BL Tubular Chime, BL Vibes Tremolo, BL Vibraphone Soft, BL Wind Chime, BL Wraith Bell
- **Brass (13):** BR Big Synth Horns, BR Brass Fanfare, BR Brass Section, BR Funk Brass Stab, BR Jump Brass, BR Muted Trumpet, BR Prophet Brass, BR Ragga Horn, BR Sax Synth, BR Soft French Horn, BR Swell Brass Pad, BR Synth Brass, BR Tuba Low
- **Dreamy (22):** DY Aurora, DY Cloud Nine, DY Daydream Swell, DY Dream Piano, DY Ethereal Voices, DY Floating, DY Hazy Memories, DY Hologram, DY Lullaby, DY Lush Supersaw Pad, DY Moonlit Bells, DY Northern Lights, DY Shimmer Strings, DY Snowfall, DY Soft Focus, DY Stardust, DY Starlight Keys, DY Sunset Glow, DY Tide Pool, DY Underwater Dream, DY Velvet Haze, DY Weightless
- **FX (22):** FX Alarm Siren, FX Breakdown Atmos, FX Dark Drone, FX Dark Drone DnB, FX Dial Up, FX Downlifter, FX Dub Siren, FX Glitch Machine, FX Insect Swarm, FX Laser Dub FX, FX Laser Zap, FX Radio Static, FX Riser Sweep, FX Robot Chatter, FX Space Bloom, FX Space Drone, FX Sub Drop FX, FX Tape Stop, FX Tension Riser DnB, FX Underwater Sonar, FX White Noise Riser, FX Wind Tunnel
- **Keys (49):** KY 2-Step Keys, KY Analog Piano, KY Celeste, KY Chord Memory, KY Clav Funk, KY Clavinet Pop, KY Club Rhodes, KY Digi Piano 84, KY Digital Grand, KY Dream Rhodes, KY Dreamy Liquid Keys, KY Dub Chord Delay, KY Dub Chord Jungle, KY EP Tines, KY Garage Piano Stab, KY Glass Harp, KY Glass Keys, KY Glass Organ, KY Gospel Organ, KY Hammer Dulcimer, KY Harpsichord, KY House Organ Stab, KY Juno Keys, KY Lo-Fi Keys, KY M1 Garage Piano, KY M1 House Piano, KY M1 Jungle Piano, KY OP Keys, KY Organ Chord Stab, KY Organ Drawbars, KY Phase Keys, KY Piano Air, KY Plastic Keys, KY Poly Synth Keys, KY Rave Piano, KY Shuffle Stab, KY Soft Stab Keys, KY Soulful DnB Piano, KY Stab Chord, KY Sunday Stab, KY Swing Chords, KY Toy Keys, KY Upright Felt, KY Vamp Organ, KY Vector Keys, KY Velvet Garage Keys, KY Velvet Keys, KY Warm EP Pad Keys, KY Wurly Drive
- **Lead (70):** LD Acid Lead, LD Analog Brass Lead, LD Anthem Supersaw, LD Belgian Hoover, LD Bend Garage Lead, LD Big Room Lead, LD Bright Saw Lead, LD Buchla Bounce, LD Chaos Screech, LD Chebyshev Whistle, LD Chip Arp, LD Chip Lead, LD Clipped Saw Lead, LD Crystal Lead, LD Dancefloor Lead, LD Distorted Brass Lead, LD Distorted Saw Lead, LD Dive Lead, LD Falsetto Whistle, LD Festival Supersaw, LD Flute Synth, LD Folded Lead, LD Formant Lead, LD Future Bass Saw, LD Fuzz Lead, LD Fuzz Synth Lead, LD G-Funk Lead, LD Garage Sine Lead, LD Garage Whistle Lead, LD Glide Pulse Lead, LD Glide Saw 80s, LD Glitch Crush Lead, LD Hardstyle Screech, LD Hoover Lead, LD Hyper Detune Lead, LD Hyper Glide Lead, LD Hyper Saw, LD Jungle Whistle, LD Mentasm Hoover, LD Modulo Lead, LD Money Jingle Lead, LD Nasal Reed, LD Ocarina, LD OP Lead, LD Pitch Snap Lead, LD Plaits Lead, LD Portamento Sine, LD Punk Fuzz Lead, LD Rage Anthem Lead, LD Rage Saw Lead, LD Rave Hoover, LD Screamer, LD Silk Lead, LD Siren Lead DnB, LD Siren Wail, LD Sky Arp Lead, LD Smooth Sine Lead, LD Soft Sine Lead, LD Soft Square Lead, LD Square Hero, LD Square Rage Lead, LD Sync Lead, LD Sync Scream, LD Talk Box Lead, LD Trance Lead, LD Uplift Trance Lead, LD Vocal Synth Lead, LD Wah Lead, LD Wavy Saw Lead, LD Whistle Lead
- **Pad (76):** PD 80s Poly Pad, PD Additive Choir, PD Ambient Jungle Pad, PD Analog Strings Pad, PD Analog Warmth, PD Atmos DnB Pad, PD Atmospheric 94 Pad, PD Bitcrush Chords, PD Breakdown Pad, PD Breathing Pad, PD Bright Poly Pad, PD Cathedral, PD Choir Jungle Pad, PD Choir of Glass, PD Choral Pad, PD Cloud Rage Chords, PD Coin Rain Chords, PD Comb Shimmer, PD Dark Choir, PD Dark Jungle Pad, PD Dark Matter, PD Dark Strings Pad, PD Desert Wind Pad, PD Dusk Garage Pad, PD Ethereal Liquid Pad, PD Euphoric Pad, PD Evolving Spectra, PD Filter Rise Pad, PD Gated Hyper Saw, PD Ghost Strings, PD Glacier, PD Glass Choir Pad, PD Granular Haze, PD Granular Pad, PD Harmonic Bloom, PD Harmonic Drift, PD Haze Vox Pad, PD Hyper Detune Chords, PD Ice Field, PD Jungle Strings, PD Late Club Pad, PD Liquid Pad, PD Neo Soul Strings, PD Night Drive Pad, PD Night Pad, PD Night Swell, PD Opium Chords, PD Organ Pad, PD Phase Pad, PD Phaser Strings, PD PPG Sweep, PD Prophet Vector, PD Pulse Width Pad, PD PWM Air Pad, PD PWM Strings, PD Quiet Storm Pad, PD Rage Gate Chords, PD Rage Supersaw Chords, PD Rain Pad, PD Retro Sci-Fi Pad, PD Satin Pad, PD Shimmer Pad, PD Sidechain Pad, PD Silk Pad, PD Silky 2-Step Pad, PD Soulful Garage Pad, PD Spectral Smear, PD Sub Quake Chords, PD Sunrise Sweep, PD Vault Chords, PD Velvet Room Pad, PD Void Organ, PD Vowel Pad, PD Warm Analog Pad, PD Warm Blanket, PD Warm Vocal Pad
- **Perc (13):** PC Clap Room, PC Closed Hat, PC Conga Tone, PC Cowbell 80s, PC Glitch Hit, PC Kaoss Kit Hit, PC Metal Hit, PC Rim Click, PC Snare Crack, PC Synth Kick, PC Synth Tom, PC Tabla Bend, PC Tom Electro
- **Pluck (56):** PL Bell Pluck, PL Bright Saw Pluck, PL Bubble Pluck, PL Chime Pluck, PL Chord Stab, PL Clipped Pluck, PL Deep Pluck, PL Detuned Stab Pluck, PL Digital Bells, PL Distorted Chord Stab, PL DnB Pluck, PL Dreamy Rage Pluck, PL Drop Pluck, PL Funky Wah Pluck, PL Future Pluck, PL Glass Pluck, PL Glassy Garage Pluck, PL Guitar Pick, PL Hardcore Stab, PL Harp Glint, PL Hoover Stab, PL Hyper Pluck, PL Island Pluck, PL Jump Up Stab, PL Kalimba Drop, PL Koto Pluck, PL Liquid Pluck, PL Lush Pluck, PL Mallet Pluck, PL Marimba Pluck, PL Muted Guitar, PL Neuro Stab, PL Nylon Pluck, PL Orchestra Rave Hit, PL Overdrive Stab, PL Pizz Pluck, PL Pizzicato Strings, PL Pluck Arp Glass, PL Progressive Pluck, PL Punch Saw Pluck, PL Rage Chord Pluck, PL Rage Pluck, PL Rave Stab 92, PL Rave Stab DnB, PL Rubber Pluck, PL Shamisen, PL Shuffle Pluck, PL Sitar Pluck, PL Snap Pluck, PL String Pluck, PL Sync Pluck, PL Synth Harp, PL Tropical Pluck, PL Ukulele, PL Water Drop, PL Zither
- **Rhodes (25):** RH Jazz Jungle Rhodes, RH Late Night Rhodes, RH Liquid Rhodes, RH Rhodes Bell Mix, RH Rhodes Bell Tines, RH Rhodes Bright Bark, RH Rhodes Chorus Wide, RH Rhodes Classic, RH Rhodes Dark Velvet, RH Rhodes Dream, RH Rhodes Echo Room, RH Rhodes Hip Hop, RH Rhodes Lofi Tape, RH Rhodes Mark Drive, RH Rhodes Mellow Jazz, RH Rhodes Neo Soul, RH Rhodes Phase Ballad, RH Rhodes Stage 73, RH Rhodes Suitcase, RH Rhodes Vintage Trem, RH Rhodes Wurli Hybrid, RH Silk Rhodes, RH Slow Jam Rhodes, RH Tape Soul Rhodes, RH Velvet Tines
- **Strings (14):** ST Analog String Machine, ST Cello Bow, ST Chamber Strings, ST Cinematic Swell, ST Ensemble 78, ST Glass Strings, ST Liquid Strings, ST Low Strings, ST Solina Dream, ST Spiccato, ST String Ensemble, ST Tremolo Strings, ST Viola Warm, ST Violin Solo
- **Vocal (20):** VX Aah Choir, VX Choir Swell, VX Diva Chop, VX Eeh Choir, VX Formant Chop, VX Formant Sweep Voice, VX Garage Vox Lead, VX Ghost Vowels, VX Monk Chant, VX Ooh Choir, VX Ooh Chop, VX Pitched Vox Stab, VX Robot Voice, VX Siren Voice, VX Talk Box, VX Vocoder Lead, VX Vowel Pluck, VX Vox Chop, VX Whisper Pad, VX Yah Stab

All of them use the same macros: **1 TONE** (cutoff), **2 MOTION** (wavetable position), **3 GRIT** (distortion), **4 SPACE** (reverb).
Each one is loudness-matched the way the MPC plays it by default (Eco quality, 8 voices). A chord peaks around -6 dBFS, so there is headroom left.
Short percussive sounds sit a little lower so their attacks don't clip.
They were made with the engine itself (`tools/make_factory.cpp`) and also open in desktop Vital. Their wavetables are Kimura Taro's free wavetables (CC0),
from atsushieno/open-vital-resources. The patch folder is about 210 MB because every patch carries its own wavetables, as Vital patches do.

## Installing preset banks (.vitalbank and .vital)
Your own patches and banks go in a folder called **`Warpline/Patches`** at the root of the drive that holds the plugin.
Create it if it isn't there yet. It sits outside the plugin folder, so your banks survive plugin updates untouched.

- **Copied by hand into `VST2 Plugins`** (MPC OS 3.10.1+ with External Plugin Support): the root of the same drive
  (USB drive, SD card or the MPC's internal drive).
  ```
  <drive>/VST2 Plugins/CLVRKE - VST - Warpline/   (the plugin)
  <drive>/Warpline/Patches/                       (your patches and banks)
  ```
- **Installed with the release installer or the Open MPC Plugin Manager** (into the MPC's `Synths` folder): the drive that
  holds `Synths`, for example `/nvme/Warpline/Patches/` next to `/nvme/Synths` on a Live III (the root of the internal drive). (Not yet tested on an MPC.)

**A `.vitalbank` file** is an ordinary zip file. Vital itself unpacks it into a folder with `Presets`, `Wavetables`, `LFOs` and `Samples` inside.
1. On your computer, rename `MyBank.vitalbank` to `MyBank.zip` (or open it with 7-Zip) and extract it.
2. Copy the extracted folder into `Warpline/Patches` (for example `Warpline/Patches/MyBank/Presets/...`).
   Subfolders are fine, and only the `.vital` files are used. The wavetables are stored inside each patch, so the separate
   `Wavetables` folder is not needed (you can leave it there or delete it).
3. Reload Warpline on the MPC: remove it from the track and load it again, or reopen the project. The list is read when the
   plugin loads. The bank's patches appear after the factory ones, each with its two-letter type code, in the Patch control
   and the browser.

**Single `.vital` files** go straight into `Warpline/Patches` or any subfolder of it. If you have Vital on your computer,
your own presets are usually in `Documents/Vital/User/Presets` (Windows) and can be copied across the same way.

Good to know:
- Up to 6,000 patches are listed in total (Init + factory + yours). Names show up to 24 characters.
- A patch is saved inside your MPC project, so a project still sounds right after you remove the bank.
- If a patch shows `Error` in Status, the file could not be read; `n adj` means a CPU limit (voices or unison) was lowered for it.
- Only install banks you have the right to use. Vital's own factory presets and commercial packs can't be shared with the plugin,
  but your own copies load fine.

## Files
- `skins/`: the custom screen (built by `tools_build_skin.py`) · `tools_preview_skin.py`: page previews
- `src/Warpline.cpp`: the MPC plugin (parameters, pages, patch browser, search, favourites, mod matrix, threading)
- `src/WavTable.h`: reads your own WAV wavetables (1.4) · `src/fast_cores.h`: thread placement for the engine thread (MIT,
  vendored from open-mpc/mpc-vst-plugins)
- `src/Arp.h`: the arpeggiator · `src/Granulator.h`: GRAINZ · `src/GrainzClouds.*` + `third_party/mutable/`: GRAINZ's texture
  modes (MIT, vendored, see its README) · `src/VitalCore.*`: drives one Vital engine, loads and saves .vital
- `src/VitalEngine.cpp`: unity build of the engine · `vital/`: Vital's engine sources (synthesis + the parts of common/ it needs)
- `shim/JuceHeader.h`: tiny stand-in for the few JUCE bits the engine used (macros, Base64). No JUCE is needed.
- `Content/Patches/`: factory patches · `tools/make_factory.cpp`: rebuilds them (see `tools/README.md`)

### Changes made to Vital's sources for the MPC
All changes are marked "MPC edition" in the files: tuning-file loading was removed (tunings stored in patches still load), the old-version
patch upgrader was split out of `load_save.cpp`, kissfft is included outside the `vital` namespace, the maximum polyphony is 16, on
32-bit ARM Vital's existing NEON_ARM32 fallbacks are switched on automatically, and (1.2) the voice handler has two extra mono
mod sources, `gen_1` and `gen_2`, that Warpline sets. The VitalFX effects engine is not included.

## Desktop beta (macOS AU / VST3)
`desktop/` builds the same engine as an Audio Unit and VST3 for testing in a desktop DAW (no MPC screen there: the DAW
shows Warpline's parameters). A GitHub workflow builds it on macOS and checks the AU with Apple's `auval`. See
[desktop/README.md](desktop/README.md).

## Status / honest notes
- Tested here: the native build passes every SDK host-simulator check at 32-, 128- and 512-frame blocks (state save/restore, parameter sweep, all-notes-off).
  150 real-world .vital patches loaded and played with no errors, no NaNs and none silent. Fast patch switching was stress-tested under ThreadSanitizer with no data races.
  The code also compiles cleanly for 32-bit ARM.
- **Tested on an MPC Live III** (64-bit build, 1.0.0). The 32-bit build for older MPCs has not been run on hardware.
- 1.1.0 was tested on an MPC Live III (MPC OS 3.10.1, 2026-11-20): arp, GRAINZ (all five modes, about 20-25% CPU with chords), mod matrix, search,
  favourites, drag-scrolling and tap-to-load. Before that it was tested offline with a test host and ASan.
- 1.2.0 was tested offline (2026-11-20): a test host (`tools/test_v12.cpp`) with ASan and UBSan, every table at WT POS 0 and 1,
  Gen 1 on Osc1 Level (random, and a locked 4-step loop at DEJA VU 50%), arp CHANCE and DEJA VU, a state round trip, and patch
  changes resetting the picks. Then on an MPC Live III (MPC OS 3.10.1, 2026-11-22): the wavetable picker and its menu, generative
  arp, GEN sources, USER tags and filter, the GENRE menu and the new patches all worked as intended.
- The skin is checked with the SDK's `validate.py` (versions, indices, images) and rendered as previews here. Check it on the MPC's screen too.

## Licence
**GPL-3.0-or-later** (see `LICENSE`). Vital is © Matt Tytel and released under GPLv3 (https://github.com/mtytel/vital).
If you share this plugin, share its source too (this folder). "Vital" is Matt Tytel's trademark, so this edition has its own name, Warpline. It is not made or endorsed by Vital Audio.
The MPC Plugin SDK framework (`framework/`, MIT) is linked unchanged. GRAINZ's texture modes use Emilie Gillet's open-source granular
processor and stmlib (MIT, `third_party/mutable/LICENSE`; one fix, listed in `third_party/mutable/README.md`). "Mutable Instruments" is a
registered trademark, and Warpline isn't made or endorsed by Emilie Gillet or Mutable Instruments. kissfft is BSD-3-Clause and nlohmann/json is MIT.
