# Repairing a mix, judging it and running the work

How a finished mix is changed without disturbing what is already approved, how a
second reviewer is used, what the measurements are worth, and how long jobs are
run. It continues [TRAINED-VOICES.md](TRAINED-VOICES.md).

## Change an approved mix by adding to it

Mixing the song again from its parts moves every level a little, and passages the
owner liked come out different. When most of a version is approved, keep its stereo
mix as the base and add only the difference.

1. Copy the approved files under a new name first. Every later step reads the
   copy, so the repair can be run again from the same start.
2. Compute the change on the dry lead: the new take minus the old one, in the
   window being repaired.
3. Add it with the lead's own gain, place in the stereo picture and room. Measure
   the old lead's gain from the mix. Do not assume it.
4. Check that nothing of a replaced singer is left. Fit the new mix as a sum of the
   new lead, the old lead and the band. The old lead's share should be about 0.001
   or less.
5. Limit only where the sum goes over the peak. Smooth the gain over 20 to 30 ms.

### Rebuild a window from the band alone

Where several voices are replaced at once, their places and gains are not all
known, and subtraction leaves a ghost. Then build the window again:

1. Find the band's gain in the mix from a passage with no singing.
2. In the window, cross over from the old mix to the band at that gain.
3. Add all the new voices on top.
4. Listen to the two borders. The room of the old voices must not stop dead.

### Prove that the rest is untouched

Subtract the old mix from the new one. Outside the planned windows the difference
must be zero, and inside an approved solo it must be zero sample for sample. List
every second where the two differ and compare the list with the plan. The room of a
changed line rings on past its window, so allow for that outside locked passages.

Compare the lossless files. Two encodes of the same mix differ on their own.

## A second reviewer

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

### Keep the task small

A reviewer's quota is limited, and mixing uses it up. Ask for findings and do the
singing, mixing and repairs yourself, unless the owner asks for more.

One question for each review works best. A task file that gave a usable answer in
about ten minutes had these parts:

- the complaint, in one sentence, and which singer it concerns most
- the files, what each holds, and which one is the reference
- how the voices were made, so that the reviewer can look for causes
- a fixed number of findings, worst first, each with start and end time, singer,
  sound, what is wrong, the measured figure and one recommended cure
- the same rows as a JSON file, so that a repair script can read them
- a short list of causes in the chain and how to stop them from returning
- a request to mark what is measured and what is guessed
- no audio to be changed, and no use of the graphics card

Move older task and answer files aside before the run. Otherwise the reviewer
finds the old report and has to work around it. Use its measurement scripts again:
the list of times it prepares often covers more places than the findings it
reports, and a repair can go through all of them.

## Judging a version

The owner's ears decide. The measurements find faults and choose between takes,
and they cannot say that a song is good.

| The measurement says | It can be trusted for | It cannot tell |
|---|---|---|
| breaks, growls, leaps in the tune | where to look, and whether the repair took | whether the phrase moves anyone |
| share of words recognised | a line that lost its words | small differences: a version with one point less was the accepted one |
| level and colour against the record | a buried line, a dull voice | whether the character suits the song |
| difference from the approved mix | that a locked passage is untouched | nothing about the new parts |

- Report a check that did not improve, next to the ones that did.
- When a comment gives a time, measure that spot before answering. The owner has
  been right about the place nearly every time. The first guess at the cause was
  often wrong.
- Two comments on the same spot mean that the last cure was wrong. Undo it and go
  back to the record's tune before trying another.
- Lock what is praised, with its times, in the notes at once. Later versions copy
  it unchanged.
- Every version is a new file in a new folder. A finished song is not worked on
  again.
- Announce a version when its file is in `output/`, with the full path, and say
  which seconds to listen to first.
- The owner sets the order of the queue. When one kind of version is asked for
  first, it goes before everything already waiting.

## Running long jobs

- Run one heavy chain at a time. Mixing, separation and training each need
  several gigabytes of memory, and two chains together have slowed the computer
  to a stop.
- All work on the graphics card goes through one shared lock. Take it only for the
  model's own run, and let it go between batches so that another job can have a
  turn. A check that finds the lock taken waits in the background.
- Never edit a shell script that is running. The shell reads it as it goes, and a
  changed file makes it continue from the wrong place. Write a new file and move it
  over the old name, or wait.
- A publishing step at the end of a chain will publish a trial. Hold it back with a
  marker file, and publish by a separate step after the checks.
- A step that repairs the casting must mark its choices, or a later automatic step
  trades them back.
- Stop only the jobs you started.
- Write each comment from the owner into the notes before acting on it. A long
  session loses its early messages.
