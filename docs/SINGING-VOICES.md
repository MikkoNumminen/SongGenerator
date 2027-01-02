# Making spoken voices sing

The tool's own renders recite or arrange spoken clips: each word keeps the
pitch it was spoken at, or is moved only as far as the planner allows. Making a
spoken voice actually sing a song is done by a separate chain that sits outside
the package today (see "Open items"). Everything below was settled by ear, one
song at a time, and the numbers are the ones that survived listening.

A voice with a singing model of its own is made another way, described in
[TRAINED-VOICES.md](TRAINED-VOICES.md) and the pages it lists.

## The engine

Each clip is re-synthesised with the WORLD vocoder (`pyworld`). The original
singer's pitch line is held steady for the length of each note ("restrained"),
a small vibrato is kept, vowels are stretched to the note's length and
consonants stay at their spoken length. Stretching consonants is what makes a
spoken voice sound processed, so only the vowels give up time.

## Pitch per voice

Each voice sings the target line moved by whole octaves only. The octave chosen
is the one that puts the line nearest the voice's own measured speaking median,
in MIDI numbers. A voice that speaks near MIDI 59 sings at shift 0. Low male
voices that speak near MIDI 40 to 44 sing an octave down. A voice forced an
octave away from its own register sounded worse by ear every time it was tried.

## A choir from a song's own parts

1. Run polyphonic note transcription (`basic-pitch`, which lives in its own
   virtual environment) on the separated vocal.
2. Deal the notes to K parts, 4 or 5, from high to low, with voice leading:
   each part moves to the nearest available note. The top and bottom parts are
   always sung. When a moment has fewer notes than there are parts, the parts
   double.
3. Give each part to a different voice. Each voice sings its own bank's
   arrangement of the song, which means its own words at its own times.
4. Make the voices differ from each other: each gets its own vibrato rate, a
   few cents of detune, a slow drift, a few milliseconds of lag and its own
   stereo position.

There are two levels. The wild level has more vibrato and more detune. It was
the favourite of most songs, though not of all, so both are always made.

A song that is mostly one melody line still works. All parts sing in unison and
are told apart by timbre and by the words each bank happens to place there.

### Mixes that worked

- A four-voice choir of four different voices.
- The same bank on all four parts.
- A hybrid where one voice sings a different bank's words than the rest. The
  contrast is what makes it work.
- Five voices.

## Added harmony, for songs with no choir

When a song has no parts to transcribe, harmony is built on top of the melody:

- A lead sings the melody, using the tool's own melody notes.
- Two further voices sing the scale notes a third and a fifth below it.
- The key is estimated from the melody with Krumhansl-Schmuckler key profiles,
  weighted by note duration, and the scale notes come from that key.

This was judged "perfect" by ear.

## Solos, with the choir on chosen words

A choir that sings all the time is tiring, and three voices singing different
words at once are a muddle. What works by ear:

- One voice leads at a time. Each gets its own passage, chosen by its range.
- The choir comes in on refrains and on single punch words, and everyone in it
  sings the same words as the lead or hums.
- A voice is never pushed outside its own comfortable range.
- A soloist has to be heard over the band. Solos are held about 3 dB over it
  after the mix.
- Stretches where the original sings but the recogniser heard no words are
  given to the soloists in turn. Left alone they come out silent.

## Singing the song's real lyrics

The tool never reads lyrics. This chain does, and it needs them written down
first.

### Getting the lyrics

Lyrics are reconstructed from three Whisper large-v3 passes: the separated
vocal twice and the full mix once. Words the passes disagree on are marked as
uncertain. Stretches with no words are left out.

### Placing each line in time

Each lyric line is located by a hand-checked time window taken from Whisper's
word times. Two automatic routes were tried and dropped. Aligning the whole
song in one go drifted by up to 20 s where vocal parts overlap. Matching
Whisper's words to the lyrics confused repeated refrains with each other.

Inside its window the line is forced-aligned with torchaudio `MMS_FA`. Each
word then gets the onset of every syllable's vowel. For Finnish, a long vowel
or a diphthong counts as one nucleus.

### Producing the words

Each voice says every distinct line several ways with a text-to-speech engine:

- as written;
- slower and calmer;
- word by word with commas between, which is the clearest version once it is
  stretched.

That is about 7 takes a line, at about 5 s a take on the GPU.

Each word is cut out of each take by forced alignment and scored by the mean
and the minimum letter confidence. The best take of each word is sung with its
syllables on the original singer's syllable onsets. A word ends before the next
word's leading consonants begin. A word given less time than it takes to say is
sung whole and compressed evenly, never split.

### Telling the voices apart

Version 1 had every voice sing every word at once on close parts, with the
colours evened out. It sounded like one voice on one note.

Version 2 changed who sings what:

- A line sung once in the song is a solo, and the voices take turns.
- A line that repeats, such as a refrain, is sung by everyone, each on a
  distinct line: the top part, a part a third under it in that voice's own
  octave, a middle part, a part a fifth under, and the bass.
- Colours are not evened out.
- Pans are wide.

An option called "big choir" has everyone sing every line. Version 2 was judged
high quality by ear.

Version 3 was judged the best render made so far, five out of five. It keeps
version 2's parts and changes these:

- The tune is read from the repeats of each line, averaged, instead of from the
  loudest note at each moment, which jumps between a choir's parts.
- Each verse line has one soloist. The others hum under it and join in on its
  last word.
- Refrains are sung in parts on the same words. One begins low under a
  different lead, and the last has every voice twice.
- Where the original sings without words, the voices sing the song's own words
  on those notes. Slogans there were heard as not belonging to the song.
- The song's own music stays under it, in the original key.

### Line ends

The engine used to let a line's last note go at the first unvoiced moment of the
original. Over a choir that moment comes at once, and one line's last vowel got
0.14 s where the original held it for 2.0 s. It was heard as swallowed words.
The first fix held the last note as long as the original's sound stayed within
15 dB of the line. On a song with a band that was enough. On a choir with no
band behind it the ends were still heard as cut, so the rule is now simpler: sing
to the end. The last note runs up to the next line when the original falls silent
for less than 1.5 s, and 0.4 s past the original's own ending otherwise. A voice
that also sings the next line stops about 0.1 s before it, to breathe. A voice
that does not rings on over its start. The last 0.16 s ease down by 9 dB, and a
closing consonant by 4 dB, so both are still heard.

### Words chopped inside a line

The same mistake sat inside the lines. The engine ended a word wherever the pitch
tracker found the original unvoiced, and a pitch tracker follows one voice. Over a
choir it reports rests that are not there: one word lasted 0.1 s and was followed
by a second of silence while the original sang on. Over one song that came to
23.5 s of silence in the leading voices where the original was sounding.

- Inside a line a word always lasts until the next one begins. Nothing is let go
  early, even if the original seems to rest.
- Never read rests from the pitch track of a choir. Use the loudness of the
  original instead.
- The silence of a stop inside a word is capped: 0.10 s for `k p t`, 0.16 s for
  `kk pp tt`. A spoken double stop can close for 0.3 s, which is a hole in a sung
  line. A double consonant still has to be longer than a single one.
- The vowels of a word are brought within 4 dB of its loudest. Spoken Finnish lets
  the unstressed syllables fall 10 to 25 dB, and held for the length of a note
  that is heard as the end of the word being swallowed.
- A vowel that was whispered in the clip is given its voice back. Otherwise it is
  silence once it is stretched.
- With no band, a hummed choir runs under the whole song, also between the lines.

A song with a band hides this fault, so a good result there says nothing about a
song without one. Check it by measurement before anyone listens: for every line,
compare the leading voice with the original, and look for stretches where ours is
more than 20 dB under its own level and the original is not. Longer than 0.25 s in
one go is a hole. The recipes folder has `check_holes.py` for this.

### The Finnish r

A rolled r is two or more very short drops in loudness, about 25 to 30 a second.
The recorded clips have them. The engine takes them for faults and smooths them
out, and what is left sounds like a speech defect. The drops have to be put back
on the finished voice, inside the r as it was sung:

- drops of 17 dB, 24 ms wide, 37 ms apart;
- two for a single r, three at the start of a word, four for `rr`;
- an r too short to hold them is given the room, out of the vowel before it;
- the place of the r comes from the letters around it. The aligner's own times put
  the start of an initial r up to 60 ms into its vowel.

Recolouring the r toward the vowels around it without the drops made it worse, so
measure any change to the r with a letter recogniser against the same clip as it
was spoken. `rr` is still the weakest by that measure.

## One bank word per sung word ("rhythm" mode)

With a bank of single words, every word the original singer sings gets one bank
word, with its syllables laid on the original syllables. Fast repeated
syllables therefore each get a word of their own.

Four fixes removed audible breaks in the voice:

- words never overlap;
- short notes are sung whole;
- short unvoiced gaps inside loud voiced stretches are filled;
- vowel aperiodicity is pulled toward the clip's cleanest fifth.

## Choosing voices

- Measure each candidate's speaking median and assign parts from high to low.
- Check a bank's language with Whisper language detection before letting it
  sing lyrics. One bank turned out not to be in the song's language.
- A voice with no voice pack can be cloned from a reference of about 12 s. The
  reference can be picked out of the voice's source recording by speaker
  embedding similarity to its bank, or assembled from the voice's own clips.
- A bank's clips can be turned into another voice by voice conversion, so that
  several voices sing one bank's words.

AGENTS.md already warns that an embedding score does not replace listening for
a converted or synthesised voice. That holds here too.

## The a cappella trap

On a choir or a cappella song the separator leaves only a faint residue of the
original singers in the instrumental stem, about 50 to 55 dB under the vocal.
Levelling that stem like a band's backing raised the residue to a normal bed
level, and the original choir could be heard singing under the new one.

A bed more than 30 dB under the vocal is now kept at its own level relative to
the vocal and is not levelled up.

The trap has an opposite. One choir song has real but sparse music that starts
75 s in. Its stem was taken for residue by its average level and left out, and
the owner missed it at once. Measure the stem over time, and listen to it, before
deciding that a song has no music.

## The default set for a new song

Every new song gets the same set:

1. the choir mixes above, at both levels;
2. the added-harmony version;
3. a version where voices sing the original lyrics.

Before any of it, record where the input song came from in the gitignored input
index. A song a bank was cut from is source material and is not rendered.

## Open items

- The choir and lyric versions are tied to one song at a time: the tune, the
  parts and who sings which line are written by hand for each.
- These scripts live outside the tool, in a gitignored local recipes folder.
  They use hard-coded local paths, and note transcription needs a separate
  virtual environment. Moving them into the package, with their settings in
  `config.py`, is open work.
