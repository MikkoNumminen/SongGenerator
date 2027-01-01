# Working on SongGenerator

Replaces a song's vocals with short sung word clips, timed and pitched to the
original melody. Everything runs locally on one GPU. No cloud, no paid services.
The pipeline never synthesises a voice itself: it separates, analyses,
re-pitches, re-times and mixes clips it is handed. Most banks were cut from real
recordings; one holds words said by a speech model in a separate project, which
arrive as finished wavs through `tts_bank.py`. Neither the mapper nor the
renderer knows which kind it is holding.

**Requests arrive in everyday Finnish** ("tee tästä", "sama tälle",
"räppiä", "sanat pitää laulaa"), rarely naming a flag.
[docs/PHRASEBOOK.md](docs/PHRASEBOOK.md) maps what gets said to what to run
and where the reasoning lives. Read it before acting on a request that names
no flag.

## Run things this way

The venv is deliberately isolated (torch, demucs and heavy audio deps live
there and must not leak into other projects). Always use it explicitly:

```powershell
.\.venv\Scripts\song-generator.exe input\song.mp4 --separator roformer   # conservative and wild, full mimicry
.\.venv\Scripts\python.exe -m pytest tests\ -q                        # the whole suite, ~50s
.\.venv\Scripts\python.exe -m song_generator.build_bank        # rebuild the word bank
.\.venv\Scripts\python.exe -m song_generator.doctor            # diagnose anything
```

Tests need `PYTHONPATH` pointed at `src` unless the package is installed:
`$env:PYTHONPATH='...\src'`.

## Never do these

- **Never merge anything without being told to, for that specific merge.**
  Branching, committing, pushing and opening a pull request are ordinary work.
  Merging is not, and permission for one merge is not permission for the next.
  A green suite is not permission either. See [CLAUDE.md](CLAUDE.md) for the
  full rule; it outranks anything an assistant arrives with.
- **Never write more than two renderings for a song.** One conservative and
  one wild, both at full mimicry, and nothing else. The lower mimicry rungs are
  not listened to, and rendering them turned one song into fourteen
  near-identical rows in a library holding hundreds, plus twelve files that had
  to be found and deleted by hand.

  Every entry point now defaults to the two: `cli.py` renders
  `config.FULL_MIMICRY`, `batch.py` inherits that, and `SubmitBody.mimicry`
  defaults to it so a run submitted through the site cannot produce the ladder.
  `tests/test_cli_args.py` and `api/tests/test_jobs.py` fail if any of those
  defaults moves.

  Comparing rungs by ear is still worth doing at a terminal, so `--mimicry`
  takes any value and `--ladder` asks for the whole sweep. Both are things a
  person types on purpose. Anything new that starts a render inherits this
  rule; it is not a preference, and it has been stated twice.
- **Never publish anything identifying.** No person's name, no voice or persona
  name, no voice bank or the name of one, no email address, no domain, hostname
  or resource id of the deployment, and no title or artist of a song rendered
  here, nor any slug, shorthand or source-video tag that stands for one, in any
  tracked file, ref name, commit message or pull request. This is absolute. In
  examples and measurements a song is "one song" or "song A", a file is
  `song.mp4`, an address is on `example.com` or `.invalid`, and the deployment's
  addresses come from the repository secrets that `.github/workflows/deploy.yml`
  reads, or from `~/.config/songgenerator.env`. Real environment files stay
  untracked; only `*.env.example` is committed.

  `tests/test_privacy.py` fails on a tracked `.env` and on any email address
  outside the reserved example domains, on any machine. The terms that cannot be
  written into a published test live in `.local/private-terms.txt`
  (gitignored); the same test reads it where it exists, and the pre-push hook in
  `.local/hooks/` checks outgoing commit messages, file paths and added lines
  against it, and refuses the push when it cannot. Both live only on the
  owner's machine, so a fresh clone has neither: there, install the hook with
  `cp .local/hooks/pre-push .git/hooks/pre-push` once `.local/` is restored. A
  worktree shares the hook, and both the hook and the test read the list from
  the main checkout when the worktree has none of its own. Terms are written in
  the syntax Python and grep share: plain words, `\b`, `[...]`, `(a|b)`.

  On the owner's machine a `.local/` without the list fails the test rather
  than skipping it.

  `.github/workflows/privacy.yml` runs the test on pull requests and on pushes
  to main. There the list is absent and only the `.env` and address checks
  run, which is still the part a stranger's change could break. The hook sees
  only pushes from this machine, never a merge made on GitHub, so before
  merging a pull request there, run `tests/test_privacy.py` locally on its
  merge result.
- **Never commit audio.** Not source material, not rendered output, not the
  word samples. All of it is excluded by `.gitignore` on extension, so it is
  refused wherever it lands. The repo is the tool, not the media.
- **Never rename or delete anything in `words/candidates/` that has no prefix.**
  Unprefixed clips are hand-reviewed by ear and cannot be regenerated. Prefixed
  ones (`TODO_`, `AI_`, `SYL_`, `EEE_then__`, `THEN_`) are machine-written and
  safe. This is enforced structurally: no prefix parses as a bank word, so an
  unreviewed clip cannot reach the bank.
- **Never hardcode a tunable.** Everything adjustable lives in `config.py`,
  grouped by stage, with the reasoning recorded next to the value. If you find
  yourself typing a number into logic, it belongs there instead.
- **Never trust speech recognition on this material.** It was tried three ways
  (whole-source, clip-by-clip, shape-ranked shortlist) and was wrong nearly
  every time on shouted singing. It is kept only as a labelling *hint*.
  Identification is done by ear.
- **Never point a tool's output at a bank somebody curated by hand.** The clips
  in a bank get renamed by ear and added to over time, and none of that is
  regenerable. `recut_bank --out` once defaulted to the directory it had first
  created, a curated bank by then, and would have written over eighteen
  hand-named recordings; it now refuses unless told otherwise, and checks again
  at write time, since a clip renamed into the folder mid-run is the same hand
  work. Any new tool that writes clips needs the same refusal.
- **Never drop a song's own music from a render.** The voices replace the
  singer and the instrumental stays under them, also when it is sparse. Render
  a cappella only when the owner asks for it. A stem can look empty by its
  average level and still hold the song's music from some point on, so check
  its level over time before calling a song bandless. Music in the mix also
  fixes the key: do not transpose the singing away from it.
- **Never sing a word cut short.** Every word a bank sings is heard whole:
  not syllabified, not clipped at its end. `arranged` cuts every placement to
  its slots by design, and `never_split` alone does not stop that, so a bank
  that must sound whole declares `fitted`, `shuffled` or `sequence` on both
  levels with `never_split`. "truncated 0" in the run report does not prove a
  word is whole either: a clip cut mid-sound in its source sounds cut
  whatever the planner does. See `docs/WORKFLOWS.md`, "Tune a bank of
  generated voices".
- **Never rewrite an approved recipe's `bank.json` for another song.** A
  declaration the owner approved by ear is kept beside itself as
  `bank.json.approved`, and the take with its seed and `.arr` logs under
  `.local/approved/<recipe>/`. A song that wants a different pace gets a copy
  of the bank with its own declaration, registered under its own name.
- **Never render a bank's own source song.** A song clips were cut from is
  source material, not a render target, and belongs in no batch. Check
  provenance in `input/SOURCES.md`, not duration.
- **Never re-separate needlessly.** Stems are cached under `work/<song>/`.
  Separation is by far the slowest stage; everything else is seconds. A new
  song is separated with `--separator roformer`, which the banks were cut
  with; the cache does not record which separator made it, so an old song
  keeps its stems unless `--force` is passed.

## Where the traps are

- **Tuning a new voice bank has a settled procedure.** `docs/WORKFLOWS.md`,
  "Tune a bank of generated voices", is the order to do it in and the
  measurement behind each decision: what the voiced fraction governs, why cuts
  go in the middle of a measured silence, which strategy survives which
  material, why the bus level is measured rather than copied, why folding beats
  pre-shifting, and why the engine is left alone. It was settled by getting all
  of it wrong first. `doctor --bank <name>` prints the measurements it starts
  from.

- **Never validate a cut with a threshold you chose.** A gate at floor+12 dB
  called a decaying vowel silence, so every check agreed the clips ended
  cleanly while they were being chopped mid-word. Three rounds of measuring
  confirmed the same mistake, because the gate decided both the cut and the
  verdict. Test a cut against the source recording on both sides of it, and cut at the
  middle of a measured silence so both sides are quiet by construction. Judging
  a clip's start by comparing its first frames to its own body is the same
  error inverted: a correct clip begins on a word, so that test flags the good
  ones and clears nothing.
- **A fix that makes a fault quieter has not found it.** Lowering the shift cap
  improved audibly broken endings twice, and the cause was the cuts both times:
  a smaller shift mangles any discontinuity less. Treat improvement as a hint
  and keep looking for the mechanism.
- **Most of these voices carry no pitch.** The generated banks measure 57 to 86
  per cent unvoiced. WORLD rebuilds an unvoiced frame from aperiodicity alone,
  so long breathy stretches came back as a tearing scratch, worst in the lowest
  voice. `render_segments` puts the original samples back wherever the source
  had no f0. Do not "fix" that by switching engines: Rubber Band never tears
  but does about twice the spectral damage to those same clips. See
  `docs/WORKFLOWS.md`, "A word breaks, scratches or loses its ending".
- **Filenames end up on Windows.** A clip's measured note goes into its name,
  and an unpitched clip once wrote a literal `?`, which is illegal, the write
  threw and an entire source was silently abandoned. Sanitise anything derived
  from measurements before it becomes a path.
- **A clip name is a contract.** `parse_phrase` in `build_bank.py` reads word
  sequences out of filenames. It deliberately refuses names ending mid-word, and
  deliberately accepts a shout spelled any of several ways. Change it carefully;
  the tests spell out the intended edge cases.
- **Speech recognition is non-deterministic by default.** Its temperature ladder
  made two runs over the same audio return 25 matches and then 3. It is pinned
  to `temperature=0.0` with beam search. Do not remove that.
- **The venv has no Triton.** The recogniser falls back to a slower DTW path and
  warns about it. Harmless.
- **A wav that exists is trusted.** The stale-cache checks only test
  `is_file()`, and `recut_bank` overwrites curated clips in place, so an
  interrupted write must never leave a truncated file at the final name.
  `write_wav` writes to a temp file beside the destination and renames it into
  place. Any new code that writes a wav goes through it, never through
  `sf.write` straight onto the final path. The temp is named `.<clip>-XXXX.tmp`
  and is removed on any failure, but a process killed outright leaves one
  behind. It is hidden from every `*.wav` glob by that suffix, which also means
  nothing will ever report it: a stray `.tmp` in a bank directory is safe to
  delete.
- **An index entry is a claim that the file exists.** `load_bank` reads
  `words.json` alone and nothing re-checks the directory, so an entry for a
  clip that was never written fails at render time, and a dropped entry
  silently removes the word from every later render. A tool that decides not
  to write a clip must drop its entry in the same run and say which clips
  that excluded; `recut_bank` shows the shape, including the `build_bank`
  command it prints as the fix.
- **A `finally` that writes a file also writes it while unwinding from a
  failure**, straight over whatever a person put there. `mine_words` used to
  replace a hand-edited `labels.tsv` that way when a re-run died mid-cut; its
  failure path now writes `labels.partial.tsv` beside the file instead, and
  numbers later partials rather than clobbering earlier ones. Any new unwind
  path that writes where hand work can live needs the same sidestep.
- **Every render needs the GPU, not just the first.** `analysis.json` is
  written on every run and never read back, so melody extraction re-runs each
  time. It is torchcrepe: one song took 167 seconds with the card and over nine
  minutes without it. Sparing the GPU by passing `--device cpu` therefore makes
  a batch slower by an order of magnitude rather than politer. To leave room
  for other GPU work, cap the share with `GPU_MEMORY_FRACTION` instead.
- **Running renders in parallel is a memory decision, not a core count.** One
  render is single-threaded and holds about 3.5 GB; eight at once against 19 GB
  free exhausted RAM and the swapping pinned the disk until the machine had to
  be restarted. The full list of what bites, including the `xargs` pool that
  outlives the shell that started it, is in `docs/WORKFLOWS.md` under "Make
  many tracks at once".
- **What a segment is asked to do is not what it sounds.** `out_dur_s` is what
  the planner allotted; what actually sounds is
  `min(out_dur_s, src_dur_s * clamp_stretch(...))`, because
  `TIME_STRETCH_RANGE` caps how far a clip may be stretched, and now also
  whatever `sustain_to_s` holds past that. Measuring timing from
  `out_start_s + out_dur_s` therefore measures the request, not the result. It
  reported silence inside words at 37% of a song's words when the true figure
  was 67%, and the wrong number was quoted before anyone caught it. Any
  measurement of what a render sounds like has to compute the sounding length.
- **Check that a deploy happened. Do not infer it from a green build.** A front
  end was rewritten, reviewed and merged with everything green, and the site
  went on serving a build six commits old. It was published by Azure DevOps at
  the time, and its trigger's path filter read `web/*`, which is not something
  this repository can settle:
  Microsoft documents `*` as not crossing a directory separator, which would
  exclude everything under `web/src`, and older servers as treating a trailing
  `*` as the directory itself, which would include it. No filter reads that way
  any more: the Azure trigger is off and the workflow that publishes filters on
  `web/**`, which GitHub documents unambiguously. What is established is the
  correlation: all five deploys this site has ever had came from commits that
  also touched `azure-pipelines.yml`, the filter's other entry, and none from a
  change to the site alone. What is **not** established is that the filter was
  the whole cause, because the merge in question did add `web/DESIGN.md`,
  directly inside `web`, which every reading of the old filter matches. The
  pipeline had stopped producing runs at all, for a reason only its own run
  list could have shown, so publishing moved to
  `.github/workflows/deploy.yml`, which is unmetered here and next to the
  code. That workflow now ends by asking the site what it is serving and fails
  if the answer is not the build it just made. Ask the same thing by hand
  whenever you are wondering:
  `curl.exe -s <site>/ | Select-String -Pattern 'main-\w+\.js'` names the
  hashed bundle, and `outputHashing` is `all`, so it changes with every build.
- **A green front-end suite says nothing about what a visitor sees.** The web
  tests assert component state, and nothing in them renders at a phone's width,
  presses Tab, or looks at a first paint. Three defects passed the suite for
  exactly that reason: a top bar that scrolled the page sideways on a phone, a
  skip link that never moved focus because its target could not hold it, and a
  stored light theme that flashed dark on every load. Check a front-end change
  in a browser, at a narrow width, with the keyboard, in both themes. See
  `docs/AI-FIRST.md`, dimension 12.
- **The other voices for `--voices` are not in this repo.** They live in a
  sibling text-to-speech project on this machine, kept as read-only source
  material here and never edited from this one. One of its engines backs an
  elderly female voice, with two reference recordings of that same speaker
  that are both genuinely her: one bundled with the engine itself, and one
  from its Finnish path's own reference cache, cloned from a Finnish
  text-to-speech finetune. The two measure 0.81 cosine similarity apart, so
  either is a correct reference; how the bank for that voice was actually
  made (text-to-speech, not voice conversion, for reasons that had nothing to
  do with which reference was used) is in `docs/WORKFLOWS.md`, "Make a
  voice-converted copy of a bank". Named voice packs live as zips in a folder
  elsewhere on this machine, each one holding a reference recording, a sample
  and metadata. Unzip into a scratch directory, never into the sibling
  project itself. Searching this repo for a voice name finds nothing;
  searching that project finds them.
- **`--voices` needs a speaker model this repo does not ship.**
  `pip install -e .[voices]` adds `speechbrain` plus four small dependencies
  (HyperPyYAML, ruamel.yaml, ruamel.yaml.clib, sentencepiece) and leaves torch
  untouched. The `speechbrain/spkrec-ecapa-voxceleb` weights it needs are not
  gated, unlike the pyannote models already sitting in the sibling project's
  voice-conversion venv, which is why `turns.py` uses that model instead. speechbrain
  wants the device spelled `"cuda:0"`; a bare `"cuda"` logs a parse warning and
  falls back to device 0 anyway. `turns.py` fetches the model into
  `work/models/spkrec` by copying: speechbrain's default links out of the
  Hugging Face cache, which Windows refuses without Developer Mode.
- **Turns are measured on sliding windows, not on `analysis.json`'s phrases,
  on purpose.** A phrase can run long in rap: one measured posse cut had 31
  phrases, several over 25 seconds, and one of them spanned an actual
  handover between singers. A phrase is not a safe proxy for a turn.
- **`--no-words` writes into the library, not just to stdout.** It writes an
  instrumental-only mp3 to `output/<song>/<bank>/`, so reaching for it only to
  force separation ahead of a real render leaves a file behind that has to be
  found and deleted by hand.
- **"This song" with nothing attached means the attachment did not arrive.**
  Ask which song rather than guessing from a recent render or from whichever
  multi-singer song happens to be sitting in `input/`.
- **Two agents in one checkout stash and commit over each other.** Working
  the same checkout concurrently is only safe when the files being touched do
  not overlap and neither side runs a state-changing git command; give each
  agent its own working tree otherwise, per the standing rule on that.
- **A converted voice can be wrong while every measurement says it is right.**
  The male voice's bank converted cleanly toward its reference and sounded
  right. The female voice's bank was converted toward a reference that was
  measurably hers (0.81 cosine similarity to her other reference), at her
  own pitch (her reference speaks at MIDI 52.8, the converted clips measured
  53.3), and it did not sound like her at all. The embedding score never
  tracked the ear: 0.40 for the voice-conversion clips, 0.53 for the
  phrase-by-phrase text-to-speech clips that came next and also failed by
  ear (a computer voice, and words the model invented), and 0.48 for the
  carrier-sentence clips that replaced both. An embedding number is not a
  pass/fail test for a converted or synthesised voice; listen before
  building the bank. See
  `docs/WORKFLOWS.md`, "Make a voice-converted copy of a bank".
- **Whistling comes out of the separator as vocals.** It lands in the vocal
  stem, the analysis finds notes in it, and a render sings words over it. There
  is no reliable automatic test for it: a pure-tone detector that found it also
  fired on held sung notes in most of the library. Keep it with
  `--keep-original` and ranges written by someone who has heard the song. See
  `docs/WORKFLOWS.md`, "Keep whistling, or anything else that is not words".
- **Generated Finnish speech must never be asked for a fragment under 60
  characters.** The sibling project's Finnish model rambles or repeats on a
  fragment shorter than its own minimum-fragment guard, 60 characters, and that
  guard only sits upstream of its audiobook path; asking the model directly for
  a bare word or phrase skips it. A take for the elderly female voice, built by
  asking for short phrases like a single shouted word (3-25 characters), came
  back saying things nobody wrote: a one-word take as a four-syllable word,
  "Eeeeee!" as "Ei, ei, ei." Say the word inside a full sentence instead; see
  `docs/WORKFLOWS.md`, "Make a voice-converted copy of a bank".
- **A bank of generated or converted speech needs `never_split` before its
  first render, not after.** Without it, a spoken or synthesised clip is cut
  into syllables and stretched to its slot exactly like sung material, and it
  survives that far worse: a bank for the elderly female voice, built with no
  `bank.json` at all, came back sounding like a computer voice, its clips fit
  at 0.59x natural speed. `docs/WORKFLOWS.md`, "Tune a bank of generated
  voices", already says `never_split` is not optional for spoken material;
  the bank was built without reading it first.
- **A generated word bank comes from the sibling project's word-bank
  script**, `scripts/build_word_bank.py` on its main branch. It says a word
  inside a carrier sentence and cuts it back out by its own recognised timing.
  Its `--voice-pack` flag takes a voice trained there. Use it rather than
  rediscovering the need for it by trial. See `docs/WORKFLOWS.md`, "A trained
  voice, the short way".
- **A float WAV is not a pure function of its samples.** libsndfile writes a
  PEAK chunk holding the wall-clock time of the write, at byte 60. Two runs
  producing bit-identical audio therefore produce files that differ by that one
  byte whenever they straddle a second boundary. Never assert that audio is
  reproducible by comparing file bytes; decode and compare the samples. This
  cost a debugging session as a test that failed about twice in a hundred runs
  and looked like non-determinism in the code.

## Keep the docs current

The aesthetic decisions in this tool are not recoverable from the code. A
number in `config.py` says what the tool does; it does not say that the shout
was taking a third of the song and had to be charged for it, or that a word
assembled from syllables carries a join where the singer's own movement should
be. Those were decided by listening, and the next person to touch a knob will
undo them by accident if the reasoning is not written down.

So when behaviour changes, update the docs in the same commit:

| Changed | Update |
|---|---|
| A new module | `docs/ARCHITECTURE.md` (a test enforces this one) |
| A term worth knowing | `docs/GLOSSARY.md` |
| A file written to disk | `docs/DATA-FORMATS.md` |
| How to do something, or a knob worth turning | `docs/WORKFLOWS.md` |
| A trap that cost time once | this file |
| A new way the owner asks for something | `docs/PHRASEBOOK.md` |
| What the ear settled about choirs, harmony or sung lyrics | `docs/SINGING-VOICES.md` |
| A fault heard in a trained singing voice, or its repair | `docs/TRAINED-VOICES.md`, and the audit table in it |
| Unclear words or consonants, or new words for a song | `docs/SUNG-WORDS.md` |
| A break, growl, leap or bad join in one line | `docs/VOICE-FAULTS.md` |
| What was settled about leads, choirs and endings | `docs/SONG-ARRANGING.md` |
| How a mix is repaired, reviewed or judged | `docs/SONG-MIXING.md` |

Measured claims belong in the docs with their numbers, since "the shout was
too loud" ages badly and "the shout was 34% of what got sung against the core
words' 29%" does not.

## Reading order

1. `docs/PHRASEBOOK.md`. What a request in everyday Finnish means here.
2. `docs/GLOSSARY.md`. What slot, unit, phrase, mimicry and fold mean here.
   These are load-bearing terms; guessing at them will mislead you.
3. `docs/ARCHITECTURE.md`. The pipeline, module by module.
4. `src/song_generator/config.py`. Every decision that can be tuned, and why.
5. `docs/WORKFLOWS.md`. The recipes for common jobs.
6. `docs/SINGING-VOICES.md`. Choirs, harmony and a song's own lyrics. Read it
   before any such request: the scripts are outside the package.
7. `docs/TRAINED-VOICES.md`. How a trained singing voice is made, audited and
   repaired. Read it before training a voice or giving one a song.
8. `docs/SUNG-WORDS.md`, `docs/VOICE-FAULTS.md`, `docs/SONG-ARRANGING.md` and
   `docs/SONG-MIXING.md`. The same method, one page for each kind of work. Read
   the one that fits the request.
9. `docs/TODO.md`. What is deliberately unfinished, including Mode B.

## Verifying a change

```powershell
.\.venv\Scripts\python.exe -m pytest tests\ -q
.\.venv\Scripts\song-generator.exe input\song.mp4 --rows 0
```

The second is the real check: it prints how many units were placed, how much of
the melody survives, and how far clips had to be shifted. Those numbers move
when behaviour changes, and they are the fastest way to see whether a change did
what you intended. `doctor` explains anything that looks wrong.

## The one thing to understand

The tool works because it **steals every musical decision from the original
singer**, when each syllable starts, how long it lasts, what note it lands on
rather than inventing any of them. That is what makes Mode A tractable and Mode B
(a song with no vocals) hard enough to be deliberately refused. Any change that
starts inventing musical decisions is going the wrong way.
