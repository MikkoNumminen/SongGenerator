# Clear words in a sung line

How the words of a song are kept recognisable when a trained voice sings them,
how consonants are repaired, and how a song is given new words. It continues
[TRAINED-VOICES.md](TRAINED-VOICES.md). The scripts named here are in
`.local/tools/` on the owner's machine.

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

## Repairing consonants

**Symptom.** Words are in tune and well sung, and still turn into other words.
Plain, high singing suffers most.

**Cause.** The fault is already in the dry lead. Conversion weakens the release
of a stop, lets a voiceless sound become voiced, and smears the noise of s and f.
Raising the treble of the whole lead does not help, because it also raises the s
and sh sounds that were fine.

**Measure.** Take the time of every consonant from the record, and compare three
things there with the record. Each is relative to the vowel that follows, since
the two recordings have different levels.

| Part | What to compare |
|---|---|
| Closure | how far the level drops in the 40 ms before p, t, k, b, d, g |
| Burst or noise | the strongest level at 2 to 5 kHz and at 5 to 12 kHz |
| Voicing | how periodic the sound is, since p, t, k, s and f should have no tone |

Allow 10 to 20 ms of error in the times. In one song 53 of 170 consonants were
faulty.

**Cure, in this order** (`duet_cons.py`):

1. Look for the same consonant in the singer's other takes. Takes sung from one
   tune share their timing, so the consonant can be cut in at the same place. Use
   the closest match, for the length of the consonant only, with crossfades of
   about 14 ms. Align the waves where the vowel takes over.
2. Lift what is still weak, in the two bands separately and by 9 dB at most.
3. Deepen a closure that is still filled, by 10 dB at most.
4. Put the line back as it was if the measured fault did not shrink.

Vowels are left alone, and so are passages the owner has approved.

**Masking is a separate fault.** Repair the dry consonant first. Then compare its
level with the band's between 2.5 and 11 kHz. Where the band is as loud or louder,
lower the band in that range by up to 4.5 dB for the length of the consonant. In
the same song 35 places needed it.

**What the result showed.** The measured fault fell from 11.3 to 1.8 on average,
over the faulty ones. The share of words a speech recogniser caught did not rise:
76% before and 75% after. The owner accepted the version as finished. Use the
consonant measurement to find and repair faults, and do not read an unchanged word
score as proof that a repair failed.

### A voiceless sound needs an empty tune

A voice model puts a tone wherever its tune has a note. When the source singer
holds a vowel where the new word has an s or a k, the consonant comes out voiced
and dull. Clear the tune for the frames the spoken model says without voice, and
fill it in where a vowel has none. Clear only whole consonants. A tune that
switches off for single frames inside a vowel makes the voice flicker, and a tune
that is empty for a whole line gives a growl, see
[VOICE-FAULTS.md](VOICE-FAULTS.md).

## Giving a song new words

**What failed.** Each word was a separate clip, stretched to its notes and then
converted to the singer's voice. The idea and the arrangement were liked. The
singing was rejected as clips laid over one another: words were chopped, the
breath and the slides between notes were missing, and neighbouring words
overlapped. Mending single words does not cure this, because the line was never
sung as a line.

**The new way. It is under test and has not been judged by ear.** Keep one
unbroken sung performance and change only what is being said.

1. Make one performance per singer that covers the whole song, built from that
   singer's approved lead where there is one.
2. Have each line spoken as a whole sentence by a speech model. The words then
   join as they do in speech. Make about three readings and keep the one a speech
   recogniser hears right.
3. Find the time of each word in the reading, and decide which notes of the song
   it belongs to.
4. Give the singer's model its content from the spoken line, laid frame by frame
   along the performance. The tune, the phrasing and the breaths come from the
   performance. The spoken audio is never heard.
5. Replace the content on held notes completely. If part of the old vowel is kept,
   the new word keeps the old word's colour.
6. Clear the tune under voiceless sounds, as above.
7. Sing each line with two settings of consonant protection, and let a speech
   recogniser choose. Then check every line for gaps and pitch before the mix.

The choir must be sung from the same new lead. When this has been heard, replace
the word "test" here with what was decided.
