# Faults in a sung line, and how to trace them

What to do when a trained voice growls, breaks, leaps or seems to jump to another
line. It continues [TRAINED-VOICES.md](TRAINED-VOICES.md). Faults of a whole voice
are in the audit table there. Unclear words are in [SUNG-WORDS.md](SUNG-WORDS.md).

| what the ear says | first suspect | section |
|---|---|---|
| a growl or hoarse noise in place of singing | a take sung from an empty tune | "A growl with no note in it" |
| the voice howls, leaps or drops | the tune the take was given | "When a voice breaks, look at the pitch curve first" |
| a long word sags or falls before it ends | an octave slip inside the word | "Falls inside a held word" |
| the voice cuts off and lands in another line | a change of take inside a word | "One take for a phrase" |
| an ending feels limp, or does not fit | the last note slides, or leaps | "The last note of a climax" |

## When a voice breaks, look at the pitch curve first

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

## Falls inside a held word

A tracker that loses a high note often reports the octave below it. The singer
then falls in the middle of a word and stays down for seconds. Plot the finished
lead every 100 ms across each long word. A drop of ten semitones or more that the
melody does not ask for is this fault. Write the held note into the curve to the
end of the word, with a small vibrato that starts late, and sing it again.

Mend the curve at its source. If the choir or a second singer takes its notes from
the same curve, a mended lead alone leaves them falling behind it.

**Do not flatten the tune.** A take once slid up by half an octave between two
lines, and the cure was a ceiling on the pitch. That removed the real melody of
four words, and the spot was rejected twice more: the voice seemed to break and
change line. The record's own curve showed a short rise and a fall there. Copy the
shape of the record's tune, moved to the singer's register, and limit only what the
record does not do.

## A growl with no note in it

**Symptom.** For one to five seconds a voice rasps or growls. The level is normal,
so a check for silence or breaks does not see it.

**Cause.** The take was sung from a tune file that is empty there, and the model
was left to make noise. Other takes of the same singer, sung from another tune
file, were whole in the same place.

**Measure.** In frames of 40 ms, take the strongest repeat of the waveform between
about 75 and 800 Hz. A sung note repeats with a strength over 0.6. In the growling
takes 0 to 3% of the sounding frames reached that, and in the whole ones 82 to 97%.

- `duet_growl.py` maps a finished mix. It lists the places where our voice is loud
  and has no note while the record sings a clear one.
- Include low notes in the search. With the lower limit too high, a healthy low
  voice is reported as a growl. Check a long list against the tune the take was
  given before believing it.
- Short or partial places also turn up in rough singing. They are a list for
  listening. Their cause has not been settled.

**Cure.** `duet_tonal.py` trades a take with no note for another take of the same
singer in the same octave. It runs in the mixing chain after the casting. Also
trade a take with one long empty stretch, even if the rest of the line is sung.

**Gate.** A song with a growl of one second or more is not published.

When a fault like this is first found, map it in the other songs as well. Here the
empty tune was confirmed in one song, and the map showed shorter places in several
others.

## One take for a phrase

Takes of one line are not interchangeable in the middle of a word. A change there
is heard as a break, or as a jump to another line, even when both takes are in
tune.

- Sing a whole phrase from one take, and choose the take by the whole phrase.
- Put the change in a breath or in the closure before a stop. Look for the
  quietest 20 to 30 ms near the planned border, and cross over there in about 40 ms.
- Look at both sides of the border. A take that starts by finishing the previous
  word repeats that word.
- When a repaired phrase ends next to an approved one, match its level and colour
  to the approved singing on both sides, and use the same place in the stereo
  picture and the same room.
- Level the phrase before it goes in. A quiet syllable in the middle of a good take
  is also heard as a cut.

If no take is good enough, sing the phrase again from several sources with one
mended tune, and let a speech recogniser and the tune check choose. Sources worth
trying are the whole vocal, two of the singer's own takes, and a take whose words
were repaired.

## The last note of a climax

The end of a big line has two opposite faults, and both were rejected.

- **Sliding down.** The record's singer lets the note fall, or the tracker loses
  it. The climax then sounds tired.
- **Leaping up.** The lead jumped four to seven semitones on the last beat to give
  the ending lift. It was in tune with the chord and did not belong to the song.

What was accepted: the lead holds the song's own last note at full strength to a
clean cut. The level rises a little through the note and does not sag. The lift
comes from the others, as a chord under the lead and one faint higher voice.

Check the band's chords under the last seconds before choosing when to stop. A
held note once ran half a second into the next chord, where the choir's note no
longer fitted. End at the change, with the band.

Two endings with the same words can share a take. If one of them is clearer, use
it for both.
