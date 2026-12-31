# Making a trained singing voice

This is the method for a voice that sings a whole song in its own right: a
model trained on recordings of one voice, which then follows a guide
performance. It replaced the vocoder route in
[SINGING-VOICES.md](SINGING-VOICES.md) for songs with their own lyrics. That
page still holds for spoken clips, choirs and slogan words.

Every rule below comes from a version the owner rejected by ear. This is the
standing method for every voice made this way, and it is meant to be corrected as
new faults are found. "Keeping the method current", at the end, says how.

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
| a word cannot be recognised at all | the content read from a layered, sung source is blurred | the line's content taken from clean speech, see "Keeping the words clear" | real words recognised in the finished mix |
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

## Arranging a song

An early version of the mixer handed out lines by whichever voice had the lowest
fault score. It gave nearly a whole song to one voice. Range decides what a singer
can do. It does not decide what the song needs.

- Write the arrangement by hand before anything is sung: a lead for each verse
  and refrain, as whole phrases.
- One or two leads can carry a whole song, with the others as the choir. Not
  every voice has to have a solo.
- A voice strong enough to lead is not put in the choir without a reason.
- Refrains grow. The first can be two voices, and the choir comes in later.
- In the choir each singer has a part: a note of the band's chord near the middle
  of that singer's range, moving as little as it can. The choir sits about 7 dB
  under the lead and sings the same words.
- Give each voice the role it is good at. A calm, low voice tells the story in
  the verses. Fast and aggressive lines go to a voice that has bite. Roughness
  added in the mix did not turn a storyteller into a shouter.
- Check the height of every line against its singer. The low lead once
  spent about half of its time too high, always in the refrains. Let a high
  voice sing the tune there and give the low voice a part of its own under it.
- Measure whose voice holds on the record before giving out the lines.
  `duet_hold.py` counts the breaks of every singer on every line. In one song
  a voice that leads well elsewhere broke on almost every line, and another held
  nearly all of them. Changing the singer cured what the repairs could not.
- Measure hoarseness too. `duet_hiss.py` compares the harmonics of the voice with
  the noise between them, for the lead and for the record. A voice without a single
  break was still rejected wherever it led, because it was 4 to 10 dB noisier than
  the record. `duet_clean.py` gives such lines to a clean voice.
- A fault in a low voice is not a reason to raise it. Compare the finished lead with
  the voice's own recordings at the same pitch first. One low voice had 8 sharp
  pulses a second in its recordings and 12 to 23 in the mix, and the register was
  right all along.
- Do not use every voice because it exists. A song written for one singer is often
  best with one lead. A choir under it is sung from the finished lead, so that the
  syllables fall together (`duet_backing.py`).
- Look at the seconds each lead gets after the last step, not in the plan. A
  later step once took a singer from over 20 seconds to 2.
- A chorus on the record is sung by the choir. If the original choir is only
  muted, the refrain sounds empty.
- Several voices that can all lead are worth more than one more choir voice.
  They let the song change hands without a drop in quality.

### What the choir sings

The choir takes its words and timing from the finished lead, and its style from
the music.

- In beat-driven music it doubles the hook. The voices sing the lead's own tune,
  the low ones an octave under it, in a small room, bright, and slightly quieter on
  each kick. Long wet chords were rejected there. `duet_hookparts.py` writes the
  parts and an empty file `TIGHT` in the song's folder switches the mix.
- In a slow song it sings harmony under the refrains and one line before them. The
  verses stay solo. `duet_ballad.py` takes the interval the record's own harmony
  uses under each note of the tune, and where the record has none, the scale tone
  that the band's chord supports.
- Let it grow. Start the first refrain with fewer voices than the last.
- Keep it off passages where the record only holds a vowel.

Speech on the record, such as an introduction, belongs to the song. Give it to one
of the singers and repair its words. Do not mute it.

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

## Keeping the words clear

A take can be healthy and in tune and still be hard to understand. Conversion
loses about half of the clarity: where the original singer's words scored 0.41
to 0.55, the converted voices scored 0.22 to 0.30.

- Use the song's published, timed lyrics as the reference. What speech
  recognition hears on the record is a guess and has wrong words in it.
- Check the timing against the recording before using it. The right words can be
  at the wrong places when the timing comes from another edit.
- Score every take, line by line, by how likely the real words are in the sound.
  Use a speech recogniser that knows the song's language. A letter model for the
  wrong language gave the record itself 0.2 and could not rank anything.
- Let the casting choose the clearest take among the healthy ones, and keep the
  same singer on each line, so that the arrangement does not change by accident.
- Takes sung from the whole vocal were clearer than takes sung from a separated
  lead (0.36 against 0.28 on one song).

Measured in the finished mix of one song, same singers and same lines:

| Voice | Before | After | Record |
|---|---|---|---|
| High voice, real words | 0.29 | 0.38 | 0.55 |
| High voice, free transcription | 0.47 | 0.59 | 0.68 |
| Low voice, real words | 0.28 | 0.32 | 0.44 |
| Low voice, free transcription | 0.39 | 0.43 | 0.57 |

Free transcription plays no part in the choice, so it is the independent check.
The gain is clear for the high voice and small for the low one. Changing the
index rate and the consonant protection, or lifting the consonants before the
conversion, moved the score by 0.02 or less.

A new choice of takes can bring new clicks and a few more breaks. Count both
again after it.

When the best take is still unclear, repair its words (`say_fix.py` and its
later versions). A synthetic voice speaks each line cleanly, each word is laid
under the sung one, and the singer's own model gets the content from the speech
and the tune from the take. No speech is heard in the result. In four songs the
free transcription of the voice alone rose from between 0.43 and 0.76 to between
0.72 and 0.92. Lines that do not gain go back to what they were.

What decides whether a line gains, over 274 lines in three songs:

- Its length. One-word lines never gained. Of lines with six words or more, under
  10% had to be put back.
- Its pace. Under 0.6 words a second, two thirds were put back. From 1.5 words a
  second up, almost every line gained.
- How clear the record is there. The times of the words come from the record, so
  shouting and layered voices leave the repaired line unclear as well.
- How the lyric file is cut. A window over 8 seconds with several phrases in it
  should be split first.

Word endings and small unstressed words are most of what is still unclear. The
score can end up above the record's own. That shows the recogniser likes clean
articulation, and it does not show that the line sounds sung.

Measure the words in the finished mix. A low lead scored 0.73 alone and 0.52 with
the band, while the high lead lost nothing. Raising the low lead by 3 dB brought
it to 0.62. Equaliser changes helped much less.

The choir must sing from the same repaired words as the lead. A choir that sang
the old, blurred words over a repaired lead took its score from 0.72 to 0.48.

A clear track of one singer can be converted with another singer's model, and
only the voice changes. It is a start and not the end: the words pass through two
models and blur again. Give each singer a second round of the repair on that
singer's own lines. In one song this took a low voice from 0.55 to 0.75.

Tell a consonant from a break by its length. In versions that were heard as whole,
closures of 30 to 50 ms were common and gaps of 60 ms or more were almost absent.
The gate allows 0.8 short ones and 0.2 long ones in ten seconds. An older limit
counted both alike and refused clearer words. Where two sing at once, measure the
sum. `duet_fill.py` fills the long gaps from another take before the mix.

The score is a guide. A mix with a good score was still heard as unclear, and
then the ear is right.

A passage with no lyrics is not a solo. Wordless backing singing was once given
to a lead voice and sounded wrong. Check such passages against the lyrics and
leave them silent or in the background.
It is a rule in the casting
now: a short passage with no real words that also comes out broken stays silent.

Some passages have lyrics but no steady pitch, such as a spoken part. The
converter then guesses the tune and the words turn into noise. Ask a speech
recogniser first whether the record itself is understood there, and check the
result the same way. Two repairs failed this check on such a passage: the record's
own sound with a steady tune, and stretched synthetic speech. The word repair
above worked. The words were spoken cleanly, only their content was laid along the
line, and the recogniser then heard them from the new voice.

The file can also have a whole verse replaced by another one. The repair then
forces wrong words into the wrong rhythm, and fast lines break up. The sign is that
the record itself scores under 0.25 for its own line. `duet_lyricfix.py` scores
every such passage against all lines of the song and says whether the line is
right, wrong or missing. Passages that are not right go back to the plain take.

When no published lyrics are found, leave the words alone. Speech recognition
fills gaps with sentences nobody sang, and a repair would make the voice sing
them.

Published lyrics may not match the recording. Score the
lines against the record's own vocal, and score the same lines in a wrong order
beside them. In one song the matching lines got 0.50 to 0.87 and the wrong order
0.01 to 0.19, and about half of the passages matched no published line. Keep the
lines that clear the wrong order by a wide margin and leave the other passages
unrepaired.

Let every line ring until the singer stops. The mixer used to close a line a
fixed 0.2 s after its marked end, and in one song that cut five line ends out of
eight while the take was still sounding. The listener heard it as words not
pronounced to the end. The line now closes when the take itself falls silent.

If the words stay unclear, find out where they are lost before training anything.
Clean speech through the same voice models was transcribed 97 to 99 per
cent right, and the base model from before any singer was as unclear on the
sung record as the finished voices. The loss was in what the content encoder
reads from a layered, sung source, so more training would not have helped.

The per-word score compares the voice with the words it was told to sing, and it
can be high for a line nobody understands. Finish with a free test: a large
speech recogniser hears the whole mix without being told the lyrics, and each
word counts as caught or lost (`duet_listen.py`). Run it on the old and the new
version and on the record. For lines that lose words, sing four variants of the
repair and let the same test choose (`duet_variants.py`, `duet_pick.py`,
`duet_apply.py`). In one song the hardest lines went from 61% to 84% of their
words.

Check that the lyric file is complete before the repair. Lines the aligner scored
low were once dropped from it without a word, and the passages were then sung as
plain conversions with no repair. In one song half of the lines were missing.
List every sung passage that has no lyric line, score the candidate lines against
the record there, and put the missing ones back. Repeated refrains are the usual
loss. Where only a vowel is sung, write no line.

## Checks before a file is handed over

- Breaks in ten seconds of singing, against the whole vocal.
- Single-sample clicks, and clipping.
  Sharp consonants are counted as clicks too, so look at the samples before
  mending. In one song eight of nine were consonants, and the record itself had
  seventeen.
- Crackle: loudness bursts a second beside the record. A very low voice scores
  high on this without any fault.
- Letters heard, line by line, and for the song's own words the real lyrics, as
  above.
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
lifted echo, a mix older than its casting, a missing arrangement, takes never
scored against the lyrics, a sung line that came out silent, a high voice's line
outside its own height, a duet one singer hardly sings in, or a lead voice that
has not been through the audit and the finish. The list of voices allowed to lead
is a file that the audit adds to. Engines that caused a rejected version refuse to
start.

Passing these does not make a version good. Two mixes passed every check there
was at the time and were rejected in the first minute. The owner listens before a
version counts as done.

### When a voice breaks, look at the pitch curve first

Most howls, leaps and breaking voices came from the tune, and other takes did not
cure them. The pitch tracker slips an octave, or follows a held note in the
background, and every take sung from that curve repeats the slip.

- Plot the curve of the bad spot against the finished lead before trying takes.
- Mend the curve and give it to the voice model as its tune. `duet_retune.py`
  does this. Where the curve follows a background note, borrow the tune from the
  same words elsewhere in the song.
- Compare the result with the record's curve. Comparing it with notes written by
  hand only confirms the same mistake.
- Mark breath only where a consonant lasts 40 ms or more. A flag that flickers
  inside a vowel switches the voice on and off.
- A mended take must stay in the cast until the mix. An automatic check once
  traded ten of them back for the raw ones. Read the cast again after mixing.
- A phrase at the bottom of a singer's range stays unclear in every take. Move it
  to the singer's strong range or give it to another singer.
- When a held word sounds like another word, compare the energy at 1.9 to 3.6 kHz
  with that at 0.6 to 1.5 kHz against the record. A dark "ee" is heard as "oo".

### A second reviewer

A mix that is good but still sounds machine made can be given to another coding
agent for review. The first trial was accepted by the owner. It found faults that
every check above had passed: the lead vanishing for a tenth of a second at the
joins between takes, held notes with a fifth of the natural vibrato, and short
pitch jumps inside a vowel.

1. Copy the song's folder. The reviewer works only in the copy, without network
   access.
2. Write the task down: the owner's own words about the version, what each file
   is, and which passages are approved and must stay as they are.
3. Ask for measurements first and repairs second, with times, before and after
   numbers and what is still uncertain.
4. Let it ask for new takes in a job file. The voice models run outside it.
5. Check the result yourself before handing it over. Subtract the old mix from
   the new one over the approved passage. The difference must be zero.

The desktop app brings its own command line program, which can be newer than the
installed one. On Windows it needs `-c windows.sandbox="unelevated"` with
`-s workspace-write`, or it can only read.

## Keeping the method current

Whoever hears or fixes a fault in a trained voice does all of this:

1. Find the cause on a pair: the bad spot, and a spot in the same song the owner
   praised.
2. Put the repair in the shared finish or mixer script, so that every voice and
   every later song gets it. A repair made in one song's folder is lost.
3. Add a measurement for it to the audit and a row to the table above, or a check
   to the gate. A rule that only this page knows will be broken again.
4. Run the audit again for the other trained voices. A fault found in one is
   usually in all of them.
5. Correct this page in the same piece of work. Remove what has stopped being
   true.
