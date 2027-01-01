# Arranging a song for trained voices

Who leads, who answers and what the choir sings. It continues
[TRAINED-VOICES.md](TRAINED-VOICES.md), whose section "Range" comes first: a part
outside a singer's good range fails whatever the arrangement is.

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

## Levels behind a lead

A choir that is right in one passage is too loud in another. These are measured
levels of the accepted version of one song, all choir voices together, compared
with the lead while the lead is singing.

| Passage | Choir against the lead |
|---|---|
| Quiet verse that should feel close | 22 to 23 dB under |
| First refrain | about 10 dB under |
| Two voices sharing a phrase | 11 to 12 dB under |
| Last refrain | 9 to 10 dB under |
| A word the whole group accents | 4 to 6 dB under |

Accents at 2 to 3 dB under the lead were too heavy and were pulled back before
the version was handed over. At the end of a song several voices at the lead's
level covered its words, and they were moved 3 to 4 dB further back.

Close the choir with the lead. Let the others breathe where the lead breathes, or
their tails fill every rest and push through as a second melody.

## Singing together

When a long solo needs life, a second singer does not have to take it over. Put a
low voice softly beside the lead through the passage, and bring the whole group in
on two or three short, important words. Take the exact times of those words from
the finished lead. The accent that leads into another singer's solo also works as
the handover.

## A choir of one singer

When a lead does not fill a large refrain, the same singer can also be the choir. Sing the line four times: twice on the tune with two different models of the
voice, and twice on chord notes below it. Spread the four wide, take out some of
the sharp s and the 2 to 5 kHz range, and give them more room than the lead.
Without the two models and small timing and pitch differences, copies of one take
sound like an effect.

## Low voices

- Keep a low voice in its low register, and give it the parts that tell
  something. Do not answer a fault in it by raising it.
- It can lead a whole phrase between two phrases of a high voice. Match its
  colour, level and room to the best solo it has in the same song.
- It supports a high voice an octave under. Use it where the record itself has a
  choir, and keep it out of the high voice's most exposed moments.
- At a climax give it the lowest chord note and let it hold. It could not
  carry a note seven semitones up: the level fell by about 12 dB.

## Endings

An ending is part of the arrangement. The rules for the last note are in
[VOICE-FAULTS.md](VOICE-FAULTS.md), "The last note of a climax".
