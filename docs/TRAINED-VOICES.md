# Making a trained singing voice

This is the method for a voice that sings a whole song in its own right: a
model trained on recordings of one voice, which then follows a guide
performance. It replaced the vocoder route in
[SINGING-VOICES.md](SINGING-VOICES.md) for songs with their own lyrics. That
page still holds for spoken clips, choirs and slogan words.

Every rule below comes from a version the owner rejected by ear. This is the
standing method for every voice made this way, and it is meant to be corrected as
new faults are found. "Keeping the method current", at the end, says how.

Four pages continue from here:

| Page | Read it when |
|---|---|
| [SUNG-WORDS.md](SUNG-WORDS.md) | words are unclear, a consonant is missing, or a song gets new words |
| [VOICE-FAULTS.md](VOICE-FAULTS.md) | a voice growls, breaks, falls an octave or changes take inside a word |
| [SONG-ARRANGING.md](SONG-ARRANGING.md) | deciding who leads, who answers and what the choir sings |
| [SONG-MIXING.md](SONG-MIXING.md) | repairing an approved mix, asking for a review, or running long jobs |

The scripts and models are on the owner's machine, outside this repo:
`.local/tools/` here, and the sibling text-to-speech project for training.
`.local/RECIPES.md` holds the commands with their real names.

## The order of work

1. Prepare the training recordings and cut training clips.
2. Train, saving several stages, and pick one by listening.
3. Audit the raw model against a voice already approved.
4. Run the finish: every pronunciation repair, for this voice too.
5. Arrange the song: who leads, who answers, where the choir comes in. For a new
   song `duet_arrange.py` writes a first draft by the rules below. Then check
   each part against the singer's range, and choose a healthy source for every
   line.
6. Mix without a trace of the original singer.
7. Check, listen, and write down what was heard.

Steps 3 and 4 are the ones that get forgotten. A new voice that has only been
trained is a raw voice, and the approved ones sounded no better at that stage.

## Training material

- Use clean solo vocals with the echo removed. Keep only the stretches where the
  voice is alone.
- About twenty minutes of singing is enough. Four minutes gave a usable but
  less certain voice.
- Speech can train a singing voice too. Take out every other speaker first.
- Hold back a few seconds of the material, so a stage can be judged on something
  the model never saw.
- The model copies the sound of the recordings as well as the voice. Dark
  recordings give a dark voice. Train recordings that sound different as separate
  models and keep them apart.
- More training is not always better. Save a stage every few epochs and compare
  them on the same line.

## The audit every new voice must pass

Let the new voice and an approved one sing the same song from the same source
performance, raw, and measure both beside the source and beside the approved
voice in its finished form. The script is `voice_audit.py`.

| what the ear says | what is wrong | what repairs it | what to measure |
|---|---|---|---|
| consonants missing, words turn into other words | the model smears k, t, p and s | the clearest of several takes for each word | a letter recogniser's score for each consonant |
| r is gone, or has become l or j | the tongue's tap is flattened | the tap put back into every r, then the voice's own recorded r where that is not enough | the r score, and the depth of the dip |
| k or l not heard at the start of a word | the burst is lost | a burst from the voice's own recordings | the score of that letter |
| a breath after k, t or p | the model adds air | the breath taken out | time from burst to voice |
| a vowel leans toward another, such as u toward y | the source's accent or a neighbouring sound | another take, or the vowel's colour moved back | the vowel's resonances over time |
| stress on the wrong syllable | levels inside the line do not follow the song | levels and lengths set from the source's stressed syllables | how the vowel levels follow the source |
| the end of a word or line is cut | the voice lets go before the source does | the last vowel held as long as the original rings | length beside the source |
| a word cannot be recognised at all | the content read from a layered, sung source is blurred | the line's content taken from clean speech, see [SUNG-WORDS.md](SUNG-WORDS.md) | real words recognised in the finished mix |
| a low voice rattles | the model and the mixer sharpen the single pulses of the voice | the pulses above 1.5 kHz softened to the level of the voice's own recordings (`duet_pulse.py`), and no saturation on a calm voice | sharp bursts a second at each pitch, beside the training recordings |
| muffled | dark training recordings | tone lifted toward the source, no more than the measured gap | level at 1 to 3 kHz and 6 to 10 kHz |

One audit showed what the finish is worth. On the same song the letter score of an
approved voice was 0.46 raw and 0.65 finished, against 0.57 for the source singer.
Its r went from 0.41 to 0.90, its t from 0.57 to 0.80 and its s from 0.54 to 0.82.
Another voice, rejected for lost consonants, scored 0.49 raw. Its training was
sound. The finish had simply never been run on it.

A new voice needs three things before the finish can run: several whole-song
takes, its own bank of recorded r, k and l sounds, and its tone measured against
its own recordings. `svc_own_sounds.py` finds the sounds in the training clips. Take
all the takes from models that sound alike. A word borrowed from a model that
sounds different is heard as another person.

## A healthy source

The model follows whatever it is given, faults included.

- A separator that splits lead from backing leaves holes where voices are
  stacked. The trained voice then breaks up in the same places. In one line it
  broke 17.5 times in ten seconds from the split lead and 1.6 times from the
  whole vocal.
- So every line is sung from both sources, and the take with fewer breaks is
  used. Count the breaks against the whole vocal, since the split lead hides
  its own holes.
- Where stacked voices make the pitch hop between singers, give the model one
  steady tune.
- A faint background choir or an instrument in the vocal stem is not singing. A
  wordless line far below the song's level, with no clear tune, stays silent.
- A chord sung by a choir has no single tune. Find one line in it first, and
  give the model only that.

## Range

- Each voice has a range where it is good, which is narrower than what it can
  reach. Measure it, and cast lines by it.
- Too high, a voice cracks. An octave down, a high voice loses its character. Both
  were rejected.
- Two octaves down is never a lead. A casting rule once ended a song that
  way, and every other check passed it. The gate now refuses it.
- When a line does not fit, change the song's key, give the line to another
  singer, or write the voice a part of its own. `duet_key.py` tries the keys
  before anything is sung and picks the one where the refrains fit the high voices
  and the verses fit the low ones.
- That part is a third, fourth or fifth from the tune, chosen by the chord. The
  best refrain so far has the low voice on the tune and the high voice on such a
  part above it.
- Change the lead by whole phrases. Handing it over inside a phrase is heard as a
  fault. Inside one passage the lead changes only when both singers get at least
  six seconds. Casting line by line made two voices swap every few
  seconds.
- When two voices sing together, each should still be heard as one person. Do not
  blend them into a choir, and do not let a low voice bury a high one.

## No trace of the original singer

An early mixer borrowed the original singer's consonants above 1.1 kHz to make
the words clearer. That let the original's rasp through, and it was heard as a
ghost crackling behind the new singer.
In the worst case the ghost sounded during 19% of the singing, 11.7 dB under the
new voice. In songs nobody complained about it was 7 to 8%, and 17 to 20 dB
under.

The same early mixer kept the record's own singers wherever several sang at once.
The owner heard at once that those lines were not sung by the new voices.

A sung-again voice never follows the original's waveform, and a copied one does,
so the leak can be measured. In two rejected mixes the original was found in 79%
and 88% of half-second windows, and in clean takes in 0 to 1%. The comparison is
made above 5 kHz only. Lower down, two voices on the same note look alike.

Consonants are now raised from the new voice's own take only. Any repair that
copies sound from the source belongs to the older route, and must not be used
where the original singer is not supposed to be heard.

## Attitude

The trained voices sounded soft beside the original. Loudness was not the cause:
its range already matched. The missing part was the roughness of the voice, a fast
flutter in loudness between 20 and 180 times a second, which was 4 to 6.5 dB short
in every voice.

The mixer reads that flutter from the original as a gain curve and applies it to
the new voice, with a lift around 3 kHz. No sound is copied. The conservative
version gets 0.6 of it and the wild version all of it. A stretch the owner has
praised is locked and left as it was.

The added roughness has a cost. Measure the loudness flutter of the record, of the
take and of the mix. If the take already matches the record, adding more is heard
as crackle. One singer went from 0.15 to 0.24 where the record had 0.16. A file
`CALM` in the song's folder lists the singers who get none.

## Checks before a file is handed over

- Breaks in ten seconds of singing, against the whole vocal.
- Single-sample clicks, and clipping.
  Sharp consonants are counted as clicks too, so look at the samples before
  mending. In one song eight of nine were consonants, and the record itself had
  seventeen.
- Crackle: loudness bursts a second beside the record. A very low voice scores
  high on this without any fault.
- Letters heard, line by line, and for the song's own words the real lyrics, as
  in [SUNG-WORDS.md](SUNG-WORDS.md).
- Which take each line really used, read from the casting file. One mix went out
  of a crashed run with the old casting, and only this showed it.
- No line sung by a silent take. A chosen take was once empty for over a second
  while the record sang, and it was heard as interference. `duet_empty.py` swaps
  such a take for a whole one right before the mix, and the gate listens for
  noise in place of a voice.
- The gate must read the newest measurement. It once read an old file and let two
  songs through that were over the limit.
- No faint echo sung out loud. The levelling once lifted a repeat that was barely
  heard on the record by 9 to 12 dB. Lines far below the song's level with no words
  of their own stay silent.
- Each version is a new file. An approved render is never written over.
- The original singer's waveform in the new vocal, as above.
- No line far below its place. A line's level used to follow the record's lead
  stem. Where the separator had put the singing in the other stem, the line came
  out 13 dB too quiet. The level now follows the whole vocal there, and the gate
  stops a line more than 8 dB under it.

These are enforced. `duet_gate.py` runs before anything is copied to `output/` and
refuses a song that fails: a leak, clipping, breaks, clicks, a hoarse lead, a
lifted echo, a growl of a second or more, a mix older than its casting, a missing arrangement, takes never
scored against the lyrics, a sung line that came out silent, a high voice's line
outside its own height, a duet one singer hardly sings in, or a lead voice that
has not been through the audit and the finish. The list of voices allowed to lead
is a file that the audit adds to. Engines that caused a rejected version refuse to
start.

Passing these does not make a version good. Two mixes passed every check there
was at the time and were rejected in the first minute. The owner listens before a
version counts as done.

## Keeping the method current

Whoever hears or fixes a fault in a trained voice does all of this:

1. Find the cause on a pair: the bad spot, and a spot in the same song the owner
   praised.
2. Put the repair in the shared finish or mixer script, so that every voice and
   every later song gets it. A repair made in one song's folder is lost.
3. Add a measurement for it to the audit and a row to the table above, or a check
   to the gate. A fault in a song, as opposed to a voice, goes on one of the four
   pages listed at the top. A rule that only this page knows will be broken again.
4. Run the audit again for the other trained voices. A fault found in one is
   usually in all of them.
5. Correct this page in the same piece of work. Remove what has stopped being
   true.
