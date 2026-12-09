#!/usr/bin/env python3
"""Writes Content/Genres.txt: the GENRE picker's tags for the factory patches.

Each line is `<patch file name>|<genre>,<genre>` (a patch can sit in several genres). The genre names must match
kGenres in src/Warpline.cpp. Every factory patch needs at least one; run this after adding patches:

    python3 tools/genres.py            (from the repo root; fails if a patch has no genre or a name is unknown)

Your own patches can be tagged the same way in <drive>/Warpline/Genres.txt.
"""
import os
import sys

GENRES = ["Trap / Rage", "Hip-Hop", "R&B / Soul", "EDM", "House / Techno", "Pop", "Synthwave / Retro",
          "Ambient / Cinematic", "Lo-Fi / Chill", "UK Garage", "DnB / Jungle", "Breakcore"]

# genre -> patch names (without the type code and .vital)
TAGS = {
    "Trap / Rage": """Coin Rain Chords; Money Jingle Lead; Sub Quake Chords; Vault Chords; Rage Supersaw Chords; Opium Chords; Distorted Chord Stab; Rage Gate Chords; Hyper Detune Chords; Bitcrush Chords;
        Cloud Rage Chords; Rage Chord Pluck; Rage Anthem Lead; Hyper Detune Lead; Clipped Saw Lead; Square Rage Lead;
        Pitch Snap Lead; Distorted Brass Lead; Punch Saw Pluck; Rage Pluck; Snap Pluck; Clipped Pluck; Detuned Stab Pluck;
        Hyper Pluck; Vamp Organ; Sky Arp Lead; Punk Fuzz Lead; Slime Reese Bass; Chaos Screech; Gated Hyper Saw;
        Overdrive Stab; Glitch Crush Lead; Wavy Saw Lead; Dreamy Rage Pluck; 808 Glide; Clip 808; Fold 808; Growl 808; Rage 808; Sub Knock 808; Sub Pressure; Rubber Sub; Rage Bell;
        Tonka Chime; Ice Toll; Lux Toll; Wraith Bell; Church Bell; Music Box; Glockenspiel; Rage Saw Lead; Siren Wail; Dive Lead;
        Fuzz Synth Lead; Hyper Glide Lead; Distorted Saw Lead; Hyper Saw; Fuzz Lead; Screamer; Portamento Sine; Dark Choir;
        Void Organ; Ghost Strings; Haze Vox Pad; Night Swell; Dark Matter; Dark Strings Pad; Night Pad; Choral Pad; Aah Choir;
        Monk Chant; Ghost Vowels; Dark Pulse Seq; Flute Synth; Ocarina; Pizzicato Strings; Synth Harp; Harp Glint; Koto Pluck;
        Sitar Pluck; Kalimba Drop; Cello Bow; Low Strings; Tubular Chime; Bowl Resonance; Snare Crack; Rim Click; Closed Hat;
        Clap Room""",
    "Hip-Hop": """Sub Quake Chords; Money Jingle Lead; Opium Chords; Vamp Organ; Slime Reese Bass; Wavy Saw Lead; Dreamy Rage Pluck; Sky Arp Lead; 808 Glide; Sub Pressure; Rubber Sub; Moog Thump; Liquid Sub; Talking Bass; G-Funk Lead; Portamento Sine;
        Soft Sine Lead; Whistle Lead; Rhodes Hip Hop; Rhodes Classic; Rhodes Lofi Tape; Rhodes Mark Drive; Rhodes Suitcase;
        Lo-Fi Keys; Upright Felt; Analog Piano; Clav Funk; Wurly Drive; Muted Trumpet; Funk Brass Stab; Brass Section;
        Sax Synth; Muted Guitar; Nylon Pluck; Guitar Pick; Pizz Pluck; String Ensemble; Chamber Strings; Violin Solo;
        Cinematic Swell; Ooh Choir; Talk Box; Vocoder Lead; Yah Stab; Synth Kick; Snare Crack; Clap Room; Closed Hat; Rim Click;
        Conga Tone; Cowbell 80s; Church Bell; Music Box; Marimba Wood; Vibraphone Soft; Toy Piano; Kalimba Drop""",
    "R&B / Soul": """Liquid Soul Keys; Garage Rhodes Stab; Soulful House Vox; Silky 2-Step Pad; Velvet Garage Keys; Soulful Garage Pad; Liquid Rhodes; Silk Rhodes; Late Night Rhodes; Slow Jam Rhodes; Velvet Tines; Tape Soul Rhodes; Rhodes Neo Soul;
        Rhodes Mellow Jazz; Rhodes Dark Velvet; Rhodes Chorus Wide; Rhodes Phase Ballad; Rhodes Stage 73; Rhodes Classic; Rhodes Bright Bark;
        Rhodes Dream; Rhodes Bell Tines; Rhodes Echo Room; Rhodes Vintage Trem; Rhodes Wurli Hybrid; Rhodes Bell Mix;
        Dream Rhodes; EP Tines; Velvet Keys; Warm EP Pad Keys; Gospel Organ; Organ Drawbars; Satin Pad; Quiet Storm Pad;
        Neo Soul Strings; Warm Vocal Pad; Harmonic Bloom; Silk Pad; Warm Blanket; Breathing Pad; Falsetto Whistle;
        Smooth Sine Lead; Talk Box Lead; Soft Square Lead; Glide Pulse Lead; Silk Lead; Soft Sine Lead; Whistle Lead;
        Smooth Sub; Funk Synth Bass; Round Moog Bass; Neo Soul Sub; Slap Synth Bass; Liquid Sub; Vibraphone Soft;
        Vibes Tremolo; Ooh Choir; Choir Swell; Whisper Pad; Talk Box; Sax Synth; Soft French Horn; Muted Trumpet""",
    "EDM": """Hyper Detune Chords; Rage Anthem Lead; Punch Saw Pluck; Detuned Stab Pluck; Gated Hyper Saw; Chaos Screech; Festival Supersaw; Big Room Lead; Uplift Trance Lead; Trance Lead; Future Bass Saw; Hardstyle Screech;
        Anthem Supersaw; Bright Saw Lead; Hoover Lead; Sync Lead; Sync Scream; Screamer; Crystal Lead; Formant Lead;
        Riddim Growl; Bounce Bass; Electro Reese; Dub Wobble; Dubstep Yoi; FM Growl; Formant Growler; Formant Wobble;
        Neuro Grind; Reese Pressure; Wobble Classic; Fat Unison Bass; Saw Stack Bass; Sync Snarl; Foldback Bass; Diode Bite;
        Drop Pluck; Future Pluck; Island Pluck; Tropical Pluck; Progressive Pluck; Chord Stab; Sync Pluck; Bright Saw Pluck;
        Lush Pluck; Pluck Arp Glass; Euphoric Pad; Sidechain Pad; Breakdown Pad; PWM Air Pad; Filter Rise Pad; Shimmer Pad;
        Bright Poly Pad; Lush Supersaw Pad; Gated Saws; Trance Gate Pad; Sidechain Stabs; Saw Sequence; Crystal Steps;
        Ping Pong Bells; Triplet Motion; Big Synth Horns; Riser Sweep; White Noise Riser; Downlifter; Laser Zap; Tape Stop;
        Glitch Machine; Vocoder Lead; Yah Stab; Vowel Pluck; Synth Kick; Clap Room""",
    "House / Techno": """Deep House Chords; Late Night Deep Chords; Dub Techno Chord; Minor Ninth Stab; Lo-Fi House Keys; Warehouse Chord Stab; 90s House Piano; Diva House Piano; Korg Organ Stab; Chicago Organ Hit; Jackin Bass; Tech House Rumble; Rolling Tech Bass; Deep Sine Pluck Bass; Disco Octave Bass; Donk Bass; Minimal Click Bass; Afro House Log Bass; Acid Squelch 909; Square Acid; Acid Rave Line; Hypno Acid; Detroit Strings; Deep House Pad; Filtered Disco Pad; Afro House Pad; Progressive House Pluck; Afro Marimba Pluck; Minimal Bleep; Techno Ping; French Filter Lead; Rave Organ Lead; House Vox Chop; Soulful House Vox; Peak Time Stab; Techno Rumble Drone; Niche Organ Bass; Bumpy 4x4 Bass; Garage Brass Stab; Speed Garage Reese; Bassline Wobble; Bassline Bounce; Organ Chord Stab; M1 Garage Piano; Club Rhodes; Deep House Organ Bass; Garage Organ Bass; House Pluck Bass; Acid Line; Squelch 303; Pluck Bass;
        Moog Thump; Bit Bass; CZ Resonance Bass; Detuned Square Bass; M1 House Piano; House Organ Stab; Stab Chord;
        Soft Stab Keys; Chord Memory; Organ Pad; Acid Arp; Pulse Train; Seq Bubbles; Morph Steps; Random Blips; Dark Pulse Seq;
        Acid Lead; Wah Lead; Modulo Lead; Buchla Bounce; Plaits Lead; Folded Lead; Bubble Pluck; Rubber Pluck;
        Funky Wah Pluck; Deep Pluck; Metallic Ring; Steel Drum; Cowbell 80s; Kaoss Kit Hit; Metal Hit; Glitch Hit; Synth Tom;
        Tom Electro; Synth Kick; Closed Hat; Clap Room; Rim Click; Plaits Thump; Dark Drone; Robot Chatter; Radio Static;
        Sidechain Stabs; Robot Voice; Eeh Choir""",
    "Pop": """Bright Saw Lead; Square Hero; Silk Lead; Vocal Synth Lead; Future Bass Saw; Chord Stab; Lush Pluck; Glass Pluck;
        Bell Pluck; Chime Pluck; Digital Bells; Marimba Pluck; Mallet Pluck; Ukulele; String Pluck; Water Drop; Tropical Pluck;
        Island Pluck; Poly Synth Keys; Digital Grand; Piano Air; Plastic Keys; Glass Keys; Juno Keys; Clavinet Pop;
        Crystal Bell; Glass Chimes; Bright Poly Pad; Warm Analog Pad; Silk Pad; Shimmer Pad; String Ensemble; Spiccato;
        Brass Fanfare; Synth Brass; Jump Brass; Aah Choir; Ooh Choir; Vowel Pluck; Yah Stab; Fat Unison Bass; Pluck Bass;
        Rubber Sub; Detuned Square Bass""",
    "Synthwave / Retro": """80s Poly Pad; Prophet Vector; PPG Sweep; Retro Sci-Fi Pad; Analog Strings Pad; PWM Strings;
        Pulse Width Pad; Phaser Strings; Analog Warmth; Warm Analog Pad; Glide Saw 80s; Analog Brass Lead; Chip Lead;
        Chip Arp; Square Hero; OP Lead; Hoover Lead; Digi Piano 84; Juno Keys; OP Keys; Vector Keys; Poly Synth Keys;
        Phase Keys; Prophet Brass; Synth Brass; Big Synth Horns; Analog String Machine; Ensemble 78; Solina Dream;
        Retro Arcade; Saw Sequence; Pulse Train; Cowbell 80s; Tom Electro; Synth Tom; Bit Bass;
        CZ Resonance Bass; Saw Stack Bass; Moog Thump; Dial Up; Laser Zap; Robot Voice; Vocoder Lead; Choir of Glass""",
    "Ambient / Cinematic": """Dusk Liquid Pad; Intelligent DnB Pad; Cyber Angel Pad; Starlight Liquid Bell; Atmos DnB Pad; Rain Pad; Ethereal Liquid Pad; Ambient Jungle Pad; Atmospheric 94 Pad; Breakdown Atmos; Aurora; Cloud Nine; Daydream Swell; Dream Piano; Ethereal Voices; Floating; Hazy Memories;
        Hologram; Lullaby; Lush Supersaw Pad; Moonlit Bells; Northern Lights; Shimmer Strings; Snowfall; Soft Focus; Stardust;
        Starlight Keys; Sunset Glow; Tide Pool; Underwater Dream; Velvet Haze; Weightless; Cathedral; Choir of Glass;
        Comb Shimmer; Dark Matter; Desert Wind Pad; Evolving Spectra; Glacier; Glass Choir Pad; Granular Haze; Granular Pad;
        Harmonic Drift; Ice Field; Spectral Smear; Sunrise Sweep; Vowel Pad; Additive Choir; Breathing Pad; Night Pad;
        Phase Pad; Dark Choir; Ghost Strings; Night Swell; Void Organ; Haze Vox Pad; Swell Brass Pad; Soft French Horn;
        Tuba Low; Cinematic Swell; Cello Bow; Chamber Strings; Low Strings; Tremolo Strings; Viola Warm; Violin Solo;
        Glass Strings; Gamelan; Bowl Resonance; Wind Chime; Tubular Chime; FM Bell Pad; Celeste; Glass Harp; Glass Organ;
        Hammer Dulcimer; Harpsichord; Harp Cascade; Gated Choir; Space Bloom; Space Drone; Dark Drone; Wind Tunnel;
        Underwater Sonar; Insect Swarm; Alarm Siren; Monk Chant; Choir Swell; Whisper Pad; Ghost Vowels; Formant Sweep Voice;
        Siren Voice; Zither; Shamisen; Koto Pluck; Tabla Bend""",
    "UK Garage": """Niche Organ Bass; Bumpy 4x4 Bass; Garage Pluck Bass; Sunday Organ Bass; Swing Organ Bass; Bassline Organ Growl; Niche Wobble; Bassline Talker; Speed Garage Wob; Sheffield Bassline; Garage Glide Sub; Bouncy Garage Sub; Warm 2-Step Sub; Garage Rhodes Stab; Dub Garage Chord; Shuffle Organ Stab; Silky Garage Keys; Bright Garage Piano; Garage Brass Stab; Minor 7 Garage Stab; Wurly Garage Keys; Garage Vowel Chop; Pitched Diva Chop; Breathy Vox Stab; Ah Chop; Garage Dream Pad; Twilight 2-Step Pad; Garage Glass Bell; Sweet Garage Lead; Garage Flute Lead; 2-Step Pluck Arp; Garage Riser; Jackin Bass; Deep House Chords; House Vox Chop; 2-Step Organ Bass; Bumpy Organ Bass; Skippy Organ Bass; M1 Organ Bass; Warehouse Organ Bass; Shuffle Organ Bass; Dub Organ Bass; Late Night Organ Bass; 2-Step Sub; Garage Sine Sub; Rolling Sub; Deep Sub Glide; Warm Sub Thump; Pressure Sub; Speed Garage Reese; Bassline Wobble; Bassline Bounce; Wonky Bassline; Speed Garage Hoover; Talking Bassline; Wobble Organ Bass; Square Wob Bass; M1 Garage Piano; Garage Piano Stab; Organ Chord Stab; 2-Step Keys; Shuffle Stab; Dub Chord Delay; Velvet Garage Keys; Sunday Stab; Swing Chords; Club Rhodes; Vox Chop; Ooh Chop; Pitched Vox Stab; Garage Vox Lead; Formant Chop; Diva Chop; Silky 2-Step Pad; Dusk Garage Pad; Soulful Garage Pad; Late Club Pad; Velvet Room Pad; Garage Bell; Shuffle Pluck; Glassy Garage Pluck; Garage Sine Lead; Garage Whistle Lead; 2-Step Arp; Bend Garage Lead;
        Garage Organ Bass; Deep House Organ Bass; M1 House Piano; House Organ Stab; Stab Chord; Chord Memory; Organ Pad""",
    "DnB / Jungle": """Neuro Chainsaw; Neurofunk Squelch; Reese Growl Hybrid; Mechanical Neuro; Vowel Neuro; Crunch Neuro; Halftime Wub; Jump Up Hoover Bass; Roller Reese; Deep Space Reese; Minimal Reese; Cold Reese; Jungle Boom Sub; Dread Sub; Liquid Glide Sub; Steppers Sub; Liquid Soul Keys; Dusk Liquid Pad; Liquid Harp; Starlight Liquid Bell; Rainy Strings; Liquid Choir; Intelligent DnB Pad; Atmos Piano; Amen Era Rave Stab; Jungle Organ Stab; Ragga Lead; Soundboy Siren; Dancefloor Supersaw; Neuro Stab Hit; Jungle Brass Stab; Amen Snare Tone; Dark Atmos Swell; Rewind FX; Bleep Jungle Arp; Rave Piano Stab; Breakcore Reese; Amen Pressure Bass; Breakcore Rave Stab; Classic Reese; Rolling Reese; Dark Reese; Liquid Reese; Phased Reese; Grimy Reese; Wide Reese; Tech Reese; Smeared Reese; Halftime Reese; Snarl Reese; Neuro Reese; Neuro Growl; Jump Up Wub; Hoover Wub; Formant Yoi Bass; Robot Neuro; Metal Neuro; Talking Neuro; Foghorn Bass; Tearout Saw Bass; Grinder Bass; DnB Sine Sub; Rolling DnB Sub; Liquid Sine Sub; Halftime Sub; Pitch Drop Sub; Steppy Sub; Liquid Rhodes; Liquid Pad; Liquid Strings; Soulful DnB Piano; Atmos DnB Pad; Rain Pad; Liquid Bell; Dreamy Liquid Keys; Ethereal Liquid Pad; Night Drive Pad; Rave Stab DnB; Neuro Stab; DnB Pluck; Liquid Pluck; Dancefloor Lead; Siren Lead DnB; Hoover Stab; Jump Up Stab; Tension Riser DnB; Breakdown Atmos; Sub Drop FX; Dark Drone DnB; Jungle 808 Sub; Dub Jungle Sub; Ragga Sub; Rolling Jungle Sub; Bouncing Jungle Sub; Belgian Hoover; Rave Hoover; Mentasm Hoover; Rave Stab 92; Hardcore Stab; Orchestra Rave Hit; Jungle Strings; Ambient Jungle Pad; Dark Jungle Pad; Atmospheric 94 Pad; Choir Jungle Pad; Rave Piano; M1 Jungle Piano; Dub Chord Jungle; Jazz Jungle Rhodes; Dub Siren; Ragga Horn; Jungle Whistle; Laser Dub FX; Reese Jungle 95;
        Reese Pressure; Liquid Sub; Talking Bass; Wobble Classic; Neuro Grind; FM Growl; Formant Wobble; Hoover Lead""",
    "Lo-Fi / Chill": """Lo-Fi House Keys; Lo-Fi Glitch Piano; Tape Warble Pad; Broken Music Box; Lo-Fi Keys; Rhodes Lofi Tape; Rhodes Hip Hop; Rhodes Mellow Jazz; Rhodes Suitcase; Rhodes Echo Room;
        Tape Soul Rhodes; Late Night Rhodes; Upright Felt; Analog Piano; Toy Keys; Toy Piano; Music Box; Wurly Drive;
        Kalimba Drop; Water Drop; Marimba Wood; Vibraphone Soft; Vibes Tremolo; Nylon Pluck; Guitar Pick; Muted Guitar;
        Harp Glint; Warm Blanket; Soft Focus; Hazy Memories; Velvet Haze; Sunset Glow; Dream Piano; Lullaby; Tide Pool;
        Smooth Sub; Liquid Sub; Soft Sine Lead; Ocarina; Flute Synth; Nasal Reed; Chebyshev Whistle; Radio Static; Tape Stop;
        Conga Tone; Rim Click; Seq Bubbles; Satin Pad""",
    "Breakcore": """Gabber Kick; Speedcore Kick; Distorted Kick Tone; Hardcore Thump; Bitcrush Kick; Crushed Snare Tone; Glitch Click Hit; Metal Crash Hit; Breakcore Reese; Bitcrushed Reese; Downsampled Bass; Mangled FM Bass; Amen Pressure Bass; Stutter Sub; Screaming FM Lead; Chiptune Lead; 8-Bit Square Arp; Glitch Stutter Lead; Rave Hoover Scream; Pitch Dive Lead; Broken Toy Lead; Distorted Sine Wail; Breakcore Rave Stab; Crushed Organ Stab; Mashup Orchestra Hit; Hyper Chord Stab; Glitch Chord Chop; Sad Breakcore Strings; Broken Music Box; Tape Warble Pad; Cyber Angel Pad; Lo-Fi Glitch Piano; Breakcore Noise Riser; Digital Meltdown; Bit Rain FX; Tape Stop Dive; Belgian Hoover; Rave Hoover; Mentasm Hoover; Hardcore Stab; Orchestra Rave Hit; Rave Stab 92; Glitch Crush Lead; Bitcrush Chords; Chaos Screech; Glitch Machine; Glitch Hit; Toy Piano; Music Box; Amen Era Rave Stab; Rave Piano Stab; Neuro Stab Hit; Tape Stop; Laser Zap""",
}


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Content", "Patches")
    files = {}   # short name -> file name
    for folder in sorted(os.listdir(root)):
        for f in sorted(os.listdir(os.path.join(root, folder))):
            if f.endswith(".vital"):
                files[f[:-6].split(" ", 1)[1]] = f
    tags = {f: [] for f in files.values()}
    bad = []
    for genre, names in TAGS.items():
        assert genre in GENRES, genre
        for n in (x.strip() for x in names.split(";")):
            if not n:
                continue
            if n not in files:
                bad.append(f"{genre}: unknown patch '{n}'")
                continue
            if genre not in tags[files[n]]:
                tags[files[n]].append(genre)
    for f, g in tags.items():
        if not g:
            bad.append(f"no genre: {f}")
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    out = os.path.join(root, "..", "Genres.txt")
    with open(out, "w", newline="\n") as fh:
        fh.write("# Warpline factory genres: <patch file>|<genre>,<genre>   (made by tools/genres.py)\n")
        for f in sorted(tags):
            g = sorted(tags[f], key=GENRES.index)
            fh.write(f"{f}|{','.join(g)}\n")
    counts = {g: sum(g in v for v in tags.values()) for g in GENRES}
    print(f"{len(tags)} patches -> {out}")
    for g in GENRES:
        print(f"  {g}: {counts[g]}")


if __name__ == "__main__":
    main()
