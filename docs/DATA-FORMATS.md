# Data formats

Every intermediate stage lands on disk as JSON, so state can be inspected
without re-running anything. Separation takes minutes; reading a file does not.

---

## `work/<song>/analysis.json`

What the original singer did. Written by `analysis.py`.

```jsonc
{
  "sr": 44100,
  "duration_s": 148.584,
  "tempo_bpm": 92.3,
  "beats_s": [0.51, 1.16, ...],

  "notes": [
    {
      "i": 0,                  // index
      "onset_s": 12.44,
      "offset_s": 12.71,
      "dur_s": 0.27,
      "midi": 67.3,            // unrounded; stage 4 shifts to the real pitch
      "midi_q": 67,            // nearest semitone, for reporting
      "hz": 392.4,
      "conf": 0.91,            // mean periodicity across the note
      "rms_db": -18.2,         // used to find the song's peaks
      "phrase": 3,
      "source": "both"         // "pitch" | "onset" | "both" | "start"
    }
  ],

  "phrases": [
    { "i": 3, "start_s": 12.44, "end_s": 15.02, "n_notes": 9 }
  ],

  "f0": {                      // omitted with --slim
    "hop_s": 0.01,
    "hz": [0.0, 392.4, ...],   // 0.0 where unvoiced
    "voiced": [false, true, ...]
  }
}
```

`source` records which detector opened each note, and is worth reading when
timing looks wrong. A pitch change and an energy onset have different blind
spots. Neither alone sees both a slurred note change and two syllables sung on
one pitch. So a run consisting only of `"pitch"` means the onset detector has
stopped contributing.

These are **notes, not slots**. Slots are notes after cleanup, and cleanup
happens in stage 3 so this file stays a faithful record of what was heard.

---

## `words/words.json`

The bank. Written by `build_bank.py`.

```jsonc
{
  "aah-calculator_1.wav": {
    "words": ["aah", "calculator"],
    "variant": "1",
    "source_clip": "aaahcalculator.wav",
    "duration_s": 1.6437,
    "midi": 55.2,
    "note": "G3",
    "syllables": 5,
    "word_syllables": [1, 4],
    "word_start_syllable": [0, 1],   // which syllable each word begins on
    "syllable_bounds_s": [0.42, 0.71, 0.98, 1.29],
    "syllable_midi": [57.1, 53.7, 53.2, 53.4, 52.9]
  }
}
```

`syllable_bounds_s` has `syllables - 1` entries. The split points inside the
clip. They are what make a multi-syllable word land its syllables on the
melody's note onsets instead of drifting across them.

**Hand-editable.** Add `"hand_corrected": true` to a clip and a later rebuild
keeps your boundaries instead of re-detecting them.

`syllable_midi` is measured per syllable rather than per clip, so a clip with
internal melody does not carry that movement along and land later syllables off
their targets.

The index is what a render believes: `load_bank` reads `words.json` alone, and
nothing back-fills an entry for a wav it did not cut itself. A wav in the
directory with no entry is invisible, and an entry with no wav fails at render
time. `recut_bank` therefore drops the entry for any clip it did not write,
whether the span collapsed against the new stem or the clip was left untouched
because it appeared in `--out` mid-run, and prints which clips that removed
together with the `build_bank` command that restores them.

---

## `words/bank.json`

How a bank behaves, declared beside its clips. Written by a person, read by
`banks.py`. Settings always resolve to the bank as declared: a standardised
tier is a derivative of its bank, so pointing `--words-dir` at either the
bank or its `.std` tier finds the same declaration. Optional: a bank without
one behaves exactly as every bank did before the file existed.

```jsonc
{
  "levels": {
    "conservative": {"strategy": "sequence",
                     "overrides": {"reading_speed": 0.8}},
    "wild": {"strategy": "arranged",
             "overrides": {"chant_chance": 0.55, "chant_max": 6}}
  },
  "mix": {"word_bus_lufs": -11.0},
  "never_split": true
}
```

Per level, `strategy` picks how units are placed:

- `arranged` -- the planner: units chosen by role, fit and variety from a
  seed, redrawn until every required word is covered. The default.
- `sequence` -- the recordings replayed in the order they were spoken,
  looping when they run out. The order comes from the `variant` field in
  `words.json`, which `build_bank --raw` writes as a zero-padded index in
  chronological order, so string comparison is enough; names break ties. No
  seed, no draws, no coverage redraw: two runs are identical. One time
  cursor paces the reciting: each unit is given the time it needs to be
  said at the declared pace and the next begins on the first slot after it
  stops sounding, so a spoken word is never cut short to fit its slots and
  never lands on top of the word after it.
- `shuffled` -- the same reciting, in an order drawn from the seed, so the
  two levels differ. Refused without `never_split`.
- `fitted` -- every word starts on one of the melody's notes and is never
  shorter than recorded, up to `FIT_LENGTH_RANGE` longer. Which word is
  scored on its length against the time to the next note, its own recorded
  contour against the notes it covers, and how recently it was sung. Reads
  `reading_speed` like `sequence` does.

`overrides` sit on top of the level's parameters from the playfulness block
of `config.py`, so a bank can lean a level without redefining it. Any knob
the level sets may appear, and nothing else: an override no code reads would
leave the level's own value in force with no complaint, so an unknown knob
is refused by name. They are merged onto a copy, never written into
`PLAY_LEVELS`, so a batch run cannot carry one bank's taste into the next
song. `sequence` reads exactly one of them: `reading_speed`, the pace of the
reciting, where 1.0 is as spoken and lower is slower. It must lie within the
paces the stretch engine delivers, the reciprocals of `TIME_STRETCH_RANGE`,
which is 0.5 to 2.0 as shipped: outside that range the renderer would clamp
the stretch while the planner's cursor kept the declared pace, and every
word would land on top of the word after it. The rest mean nothing to
`sequence`.

`never_split` keeps every clip whole: one segment, one pitch shift, fitted
to the time the plan gives it rather than cut apart into syllables, because
half a spoken word is not a shorter word. It applies to every level the bank
has, whichever strategy places the clips. `mix.word_bus_lufs` lets the
bank's words sit at their own level against the bed, in LUFS; a speaking
voice needs more than a shouted one to be heard over a band.

`fold_by_phrase` chooses the octave once per phrase instead of once per word:
the one bringing the median of the phrase's wanted shifts nearest zero, so a
line keeps its own contour and sits, as a whole, in the voice's register. Per
word, a melody near the shift cap flipped one word up and the next an octave
down, a leap mid-line heard as the range jumping about. A single note further
than `PHRASE_OCTAVE_OUTLIER` from the phrase's line is folded back an octave,
since the pitch tracker reads a held note at half its frequency now and then.
A phrase whose melody leaps `REGISTER_JUMP` (about an octave) between two
words and stays there for two words and `REGISTER_MIN_S`, a second singer an octave
away or a whole stretch read at half its frequency, is decided in runs with an
octave each, so no part of it sits an octave from the voice. The cost is a real
octave leap that the melody then holds: the run after it is sung in the voice's
register like the one before. The shift cap does not apply to a bank declaring it.

`legato` holds each word's last syllable on into the next word wherever the
original singer did not rest between them: a gap no longer than
`LEGATO_REST_S`, which is `PHRASE_GAP_S`, between the last note under one
word and the first under the next. Whatever the phrase numbers say, since
`group_phrases` also cuts a long line at `PHRASE_MAX_S` where nobody paused.
Everything sung together in the original is sung together here. A sung bank whose clips are shorter than the original's long
notes otherwise leaves a gap after every word, heard as many small words over
a line sung as one. WORLD holds by repeating a voiced frame; Rubber Band
stretches the syllable, up to `HOLD_STRETCH_MAX`. Refused with
`never_split`, whose clips have no syllables to hold.

`borrow_vibrato` gives every syllable sounding at least `VIBRATO_MIN_S` the
original singer's own vibrato from the same moment: her pitch contour from
`analysis.json` minus its moving average over `VIBRATO_SMOOTH_S`, so the shake
and not the melody, clipped to `VIBRATO_MAX_ST`. Rubber Band takes it in its
real-time mode, the pitch set every `VIBRATO_BLOCK` samples; WORLD adds it to
its per-frame shift.

`defaults` says how the bank's voice is rendered best, for whatever the
command line leaves out: `swallow` (a positive number of words, as for
`--swallow`), `engine` (`world` or `rubberband`) and `separator` (`demucs`
or `roformer`). Naming the bank then brings them along, from the command line
and from the site alike, and the run reports which it took. A flag typed on
the command line always wins. With `--voices`, each voice's own swallow is
taken; an engine or separator only when every voice declaring one agrees,
since a run has one of each.

```jsonc
{"defaults": {"engine": "rubberband", "separator": "roformer", "swallow": 1.8}}
```

Anything that would change what plays without saying so is refused by name
rather than defaulted or ignored: an unknown default key or value, an
unknown strategy, a level name that is
not one of the levels in `config.py`, an override knob no level defines, a
`reading_speed` outside the engine's range, a `never_split` that is not a
JSON boolean, and a section of the wrong shape. A bank that declared
`sequence` and silently got `arranged` would still play, in the wrong order,
which is the failure the file exists to prevent, and a misspelled level or
knob is the same failure spelled differently. A `reading_speed` or
`word_bus_lufs` that is not a number is refused the same way, naming the
file, instead of surfacing as a type error deep in the mix. The behaviour of
a bank that declares nothing is pinned by `tests/test_determinism.py`.

---

## `work/<song>/turns.json`

Who is singing when, for `--voices`. Written and read by `turns.py`.

```jsonc
{
  "settings": {
    "model": "speechbrain/spkrec-ecapa-voxceleb",
    "window_s": 2.0,
    "hop_s": 0.5,
    "min_voiced": 0.4,
    "distance": 0.6,
    "min_turn_s": 4.0
  },
  "vocal": "3f1c...e9",
  "turns": [
    { "start_s": 0.0, "end_s": 91.4, "speaker": 0 },
    { "start_s": 91.4, "end_s": 132.8, "speaker": 1 }
  ]
}
```

The first and last turn always reach to the start and end of the song, so
every moment belongs to somebody. `speaker` is a cluster index, not a voice:
`take_turns` hands turn 0 to the first `--voices` bank, turn 1 to the second,
and cycles, regardless of which speaker cluster a turn carries.

`settings` records what a measurement was made with. It is checked, not just
stored: a run reuses the file only when every value still matches
`turns.settings()`, and re-measures otherwise. That is what makes a boundary
moved by hand stick: editing `start_s` or `end_s` on a turn changes nothing
`settings` looks at, so the edited file is still read back on the next run
against the same song and the same config.

`vocal` is a SHA-1 of the vocal stem the turns were measured on (every 64th
sample, since a stem is a hundred megabytes and this runs on every multi-voice
render). Separating a song again (`--force`, or another separator) writes new
stems to the same paths, and turns measured on the old stem would otherwise be
laid over the new one. The notes are left out of it on purpose, although they
decide which windows are embedded: the melody analysis runs again on every
render and is not bit-stable (one song gave 1004, 998 and 988 notes on three
runs), and keyed on them the turns were measured again every time.

A file that is measured again is never written over: it is moved to
`turns.previous.json`, or the next free `turns.previousN.json`, hand edits and
all, and the run says where, so a boundary moved by hand can be copied across
into the new file.

A hand edit that cannot be used is refused with an error naming the file:
a turn missing `start_s`, `end_s` or `speaker`, a value that is not a number,
a turn that starts before the song or does not end after it starts, turns out
of order or overlapping, or no turns at all. Extra fields are ignored.

---

## `work/<song>/voices/<bank>/arrangements/<seed>-<level>.arr`

Where a `--voices` run's arrangement logs land, one folder per bank so two
voices at the same seed and level do not share a filename. Otherwise this is
the same `.arr` format described next. Each log holds only the lines that voice
sings in the take: every voice is arranged over the whole song, but a log of
that whole-song arrangement read as a take in one voice that nobody heard.
Its seed header is the seed that voice's draw survived on; the run's own seed,
printed as `play <level>, seed N`, is the one that brings the whole take back.

---

## `work/<song>/arrangements/<seed>-<level>.arr`

What gets sung where, for one run. Written by `arrange.py` on every render,
never overwritten, so an older arrangement stays reproducible.

```
# SongGenerator arrangement
#   song    some_song
#   bank    words.std
#   level   wild
#   seed    543686
#
#   at      when it starts. The song decides the slots; this locates the line.
#   x<n>    how many melody slots it covers.
#   =<s>    how long it is given, in seconds. Optional.
#   words   what is sung there, in order. This is the part to edit.
#   [take]  which recording. Delete it and the best fit is chosen for you, or
#           the words are built out of slices if nothing recorded says them.

phrase 1
   0:02.57  x8  =2.37  delta bravo kilometer    [delta-bravo-kilometer_1.wav]
   0:04.94  x6  =1.96  tango delta tango        [tango-delta-tango_1.wav]
   0:07.26  x1  =0.35  aah                      [aah_1.wav]
```

`phrase N` counts the phrases the mapper sings to, which are the detector's
phrases after cleanup has merged blips, split held notes and capped anything
too long to be one phrase. They do not line up with the `phrase` field on a
note in `analysis.json`, and neither is wrong: that file records what was
heard, this one records what the tool sang to.

The span is written because it cannot always be derived: a word may be held
across a leftover slot, which widens what it is given without adding a note to
land on. Omit it in a hand-written file and the slots decide.

A take made with `--swallow` carries one more header line after the others,
`#   swallow 3.0600 from 2.6 words`: the notes per bank syllable its slots were
folded to, and the `--swallow` value that grid came from. The lines are laid
over that grid, and `--arrangement` rebuilds it from the figure in the log, so
`--swallow` need not be typed again; the filename is tagged from the words
figure. An explicit `--swallow` that disagrees with the log is refused rather
than winning. A log without the line was made on unswallowed notes, which is
every log written before the line existed.

**Two-way on purpose.** The tool writes it and a person can edit it and feed
it back:

```powershell
.\.venv\Scripts\song-generator.exe input\song.mp3 --arrangement <path>
```

Replay rebuilds the placements from the file rather than replanning, so an
edited file produces what it says and nothing else. Change the words on a
line, delete a line, or delete a `[take]` to let the tool pick the recording.
A sequence nobody recorded is assembled from slices on demand, so any order of
the bank's words can be asked for, whether the generator would have chosen it
or not. That is what makes this the format a "supply your own lyrics" mode
would read, without that mode existing yet.

Refused rather than guessed: a word that neither the vocabulary nor the
bank's own clips hold, a line that cannot be anchored to a slot, a sequence
the bank cannot say, and a seed that does not read as a number. The bank's
words count because the arrangement belongs to a bank and the bank decides
what words exist: one cut with `build_bank --raw` calls every unit `raw`,
which no vocabulary has, and its own log still has to replay. The seed is load-bearing on replay, since the pool
of slices and invented orders is rebuilt from it; substituting a default would
play a different arrangement under this file's name. A silently misaligned or
dropped word would still play, which is why none of them are tolerated. A file
with no seed line reads as seed 0.

Each level of a run writes its own file, so a run produces two.

---

## `words_<bank>.std/standardized.json`

How each derivative was made, and what it was made from. Written by
`standardize.py`.

```jsonc
{
  "format": 1,
  "params_sha256": "9f2c...",     // every threshold and target, as one hash
  "shout_mode": "offset",
  "source_dir": "words",
  "clips": {
    "aah-calculator_1.wav": {
      "source_sha256": "4a81...", // of the recorded clip's bytes
      "source_bytes": 302444,
      "trim_head_s": 0.012,       // what syllable_bounds_s was shifted by
      "trim_tail_s": 0.43,
      "lufs_before": -24.8,
      "lufs_after": -20.0,
      "gain_db": 4.8,
      "ceiling_limited": false,   // true = could not reach target without clipping
      "levelled": true,           // false = a shout under shout_mode "as_recorded"
      "group": "shout"
    }
  }
}
```

Staleness is decided by hashing, never by names or timestamps: a clip re-cut to
the same length under the same name is exactly the case a naming convention
cannot see. `params_sha256` covers the thresholds too, so editing one in
`config.py` makes every derivative read as stale even though no source moved.

```powershell
.\.venv\Scripts\python.exe -m song_generator.standardize --check
```

Reports **stale** (source changed), **new** (source has no derivative),
**missing** (manifest claims one that is not on disk), **orphan** (derivative
whose source is gone) and **drifted** (parameters moved, so all of them are).
Exits non-zero unless everything matches, so it can gate a build.

The tier alongside it is an ordinary bank: `words.json` in the same directory,
with `duration_s` and `syllable_bounds_s` rewritten to match the trimmed audio.
`--words-dir words.std` reads it like any other.

---

## `work/<song>/detect.json`

The Mode A / Mode B verdict and the numbers behind it.

```jsonc
{
  "vocal_present": true,
  "vocal_lufs": -22.4,
  "mix_lufs": -19.0,
  "rel_lu": -3.4,          // vocal relative to mix; the robust measure
  "voiced_frac": 0.494,
  "f0_backend": "torchcrepe",
  "reasons": []            // populated only when refused
}
```

Both tests must pass. They fail on different things: loudness catches a
near-silent stem, voicing catches one that is loud but full of instrumental
bleed. `reasons` says which line was crossed, so a misclassification is
diagnosable rather than mysterious.

---

## `words/labels.tsv`

Optional alternative to renaming files. Tab-separated, parsed as **utf-8-sig**
because Notepad and PowerShell both write a BOM.

```
word	variant	start	end	syl	pitch	candidate
bravo		0.090	0.480	2	F3	c01.wav
?		4.060	4.900	5	F#3	c06.wav
```

`?` or `-` skips a row. Lines beginning `#` are comments.

`variant` becomes part of the output filename (`<word>_<variant>.wav`), so it
may only contain the letters `a-z`, digits, `_` and `-`. Empty is fine; a
counter is substituted. Anything else, a slash or `..` in particular, is
refused with the line number, because it would let a hand-edited row write
outside the bank directory. The letter range is meant literally and excludes
accents, so `hä` is refused: a bank filename has to survive every tool that
reads it.

It is lowercased on the way in, like the word column. Windows filenames are
case-insensitive, so `Low` and `low` name one file, and without folding them
together two rows would validate, neither would trigger the collision counter,
and the second clip would replace the first while `words.json` claimed both.

`mine_words` writes this file even when a run dies mid-cut, so whatever was
cut is still reviewable: every candidate keeps its row, and a clip that was
never written simply has no filename in the last column.

When the folder already holds a `labels.tsv`, an interrupted run does not
replace it, because the existing file may carry the hand-typed words above and
fresh auto rows would erase them. The partial rows go to `labels.partial.tsv`
beside it instead (`labels.partial2.tsv` and so on when earlier interruptions
already claimed the name), and the run says so on stderr. A run that finishes
still overwrites `labels.tsv` as it always has, since its rows then describe
every clip on disk.

---

## `roots.json` (read, not written)

The one format this project reads but does not produce. A speech engine needs
a dependency stack this repo deliberately does not carry, so synthesized takes
are rendered elsewhere and arrive as a directory of wavs plus this index.
`tts_bank` reads it; nothing else in the pipeline knows it exists.

```jsonc
{
  "format": "<producer>-word-bank/1",
  "sample_rate": 24000,
  "roots": [
    {
      "file": "fi/roots/nolla_basic.wav",
      "language": "fi",
      "word": "nolla",
      "expression": "basic",
      "text": "Nolla.",
      "take": 0,
      "takes_rolled": 4,
      "duration_s": 0.76,
      "peak_dbfs": -15.7,
      "lufs": -34.7,
      "transcript": "nolla.",
      "verified": true,
      "carrier": false,
      "word_span_s": null,
      "params": {"exaggeration": 0.5, "cfg_weight": 0.3,
                 "temperature": 0.5, "repetition_penalty": 1.5}
    }
  ]
}
```

`format` is checked and an unknown value is refused rather than guessed at.

`word` must already be in `WORD_SYLLABLES`, or the clip names built from it
will not parse and the bank comes out empty. `expression` becomes part of a
filename, so it may only hold plain unaccented letters and digits.

`sample_rate` is informational. The wavs are read through `audio_io.read_wav`,
which resamples anything that disagrees with `SAMPLE_RATE`, so a 24 kHz source
needs no special handling. It does not gain bandwidth by being resampled: a
clip synthesized at 24 kHz holds nothing above 12 kHz whatever container it
later sits in.

`params` records what produced the take and is kept for reading, not for
replaying. The engine has no seed, so the same parameters do not reproduce the
same audio, and the wav is the only artifact that matters.

`verified` is whether a transcript check confirmed the clip says its own word.
`transcript` is what was heard. A take that failed the check is not listed at
all, so every entry is a keeper.

`carrier` says whether the clip was spoken on its own or cut out of a whole
sentence. A word alone carries almost no expression, so most takes are
rendered inside a sentence written for that expression and cut back out by
their word timings; `text` is then the sentence and `word_span_s` is where in
it the word was found. Both kinds can sit in one bank, because a sentence that
keeps losing its word falls back to the word alone. Nothing on this side
treats them differently: a clip is a clip.

---

## `<bank>/candidates/pitch.json`

Written by `tts_bank`, read by `build_bank`. It states the pitch of a clip
whose pitch is known exactly, so the indexer does not have to estimate it.

```jsonc
{
  "format": "song-generator-pitch/1",
  "clips": {
    "nolla_053basic.wav": {
      "midi": 53.41,
      "syllable_midi": [53.2, 53.6]
    }
  }
}
```

Only clips built by transposing another clip belong here. Their pitch is the
original's plus a whole number of semitones, which is arithmetic rather than an
observation, and measuring it instead adds the pitch tracker's own error: the
first build of the synthesized banks put 208 of 1200 clips more than a semitone
from where they belonged, the worst by 19.

`midi` is the clip's pitch, fractional. It is not the number in the filename:
that one is rounded so a directory listing sorts by pitch.

`syllable_midi` is optional and must hold one entry per syllable of the word,
counted the way `WORD_SYLLABLES` counts it. A list of the wrong length is
reported and the clip is measured instead, because a misaligned list would
send every per-syllable shift to the wrong syllable.

A clip absent from `clips` is measured as usual, which is every clip cut from
a real recording. A missing, unreadable or malformed file costs a warning and
nothing else: measuring is always available as the answer.

## `input/SOURCES.md`

Where each song came from. Appended to by `fetch.py` on every successful
download, and edited by hand for anything that arrived another way. It lives
in `input/`, which is gitignored, so cloning the repo publishes none of the
addresses; the tracked docs only describe its shape.

```markdown
| Name | Local file | Address |
|---|---|---|
| `example_song_official_video` | `input\example_song_official_video.mp4` | https://example.com/watch?v=abc123 |
| `some_older_song` | `input\some_older_song.mp3` | unknown |
```

**Name** is the slug the whole tool keys on: `util.slugify` of the input
filename, which names the `work/` directory. A fetched file is named by its
slug on disk, so for those the two are identical by construction.

**Address** is a web link for anything fetched, a path or a note for anything
ripped, recorded or handed over. `unknown` means nobody has written it down
yet, which is a different answer from an address that does not exist.

`fetch.py` creates the file with its header when absent, inserts new rows
after the last existing table row so prose sections below the table stay
below it, and never adds a second row for a slug already listed. A fetched
file also carries its own address internally as the `comment` metadata tag,
so the index and the file each survive losing the other. It is `comment`,
not `purl`: yt-dlp writes the address to both, but ffmpeg's mp4 muxer has no
mapping for `purl` and drops it during the merge, so `comment` is the tag
that survives in the file.


Filenames carry meaning in `words/candidates/`, and the parsing is real code
`parse_phrase` in `build_bank.py`, with the edge cases pinned by tests.

```
TODO_2syl__src2__c07__1.42-1.98.wav
└──┘ └──┘  └────┘  └─┘  └────────┘
 │    │      │      │        └─ seconds in the source
 │    │      │      └────────── candidate index
 │    │      └───────────────── source, minus its shared prefix
 │    └──────────────────────── best guess, or measured syllable count
 └───────────────────────────── review state
```

An unprefixed name is a claim about content: `bravo1`, `tangodelta`,
`aahcalculator`. See `docs/GLOSSARY.md` for the prefix table.

**No prefix parses as a bank word.** That is what makes it structurally
impossible for an unreviewed clip to reach the bank, however confident a machine
guess looked.

---

## `--json` output

Every run accepts `--json` for a machine-readable summary instead of the report:
mode, tempo, note and phrase counts, median note length, and the path to
`analysis.json`.
