# Phrasebook

Requests arrive in everyday Finnish, rarely in the words the docs use. This
page maps what gets said to what it means here, what to run, and where the
reasoning lives. Read it before acting on a request that does not name a flag.

Voices are named by role, since bank names never appear in this repository:

| role | what it is |
|---|---|
| **the sung duet** | two speaking-voice banks declared `fitted` on both levels, taking turns with `--voices` |
| **the rap voices** | copies of the same banks declared `shuffled` with a high shift cap (see "Recipes by delivery") |
| **the single banks** | every other bank, rendered on its own with `--bank` |

On the owner's machine `.local/RECIPES.md` (untracked) says which registered
banks fill each role, and which takes were approved by ear. Read it when it
exists; it is the one place the real names may be written.

## Making a song

| what gets said | what it means | do this | read |
|---|---|---|---|
| *"tee tästä"*, a YouTube link | fetch the song, render it | fetch, then render with `--separator roformer` | WORKFLOWS "Fetch a song from the web", "Make a track from a song" |
| *"kaikki versiot"*, *"molemmat versiot"* | both levels, conservative and wild, at full mimicry | the default; never `--ladder` | AGENTS.md "Never do these" |
| *"sama tälle"*, *"samalla tavalla"*, *"kaikki sama"* | the same recipe and the same banks as the song before | repeat the last command with the new input | the previous request |
| *"X:n äänellä"*, *"X ja Y"*, *"jaettu heille"* | several voices taking turns | `--voices A B` | WORKFLOWS "Sing a song with several voices taking turns" |
| *"tee myös X-versio"* | one more bank, same song | `--bank X` on the cached stems | WORKFLOWS "Make a track from a song" |
| *"tee X-versio"*, X a voice trained in the sibling text-to-speech project | that voice has no bank here yet | build one first by the short way, then `--bank X` | WORKFLOWS "A trained voice, the short way" |

## Choirs and a song's own lyrics

None of this is in the package yet. The scripts are in `.local/recipes/` on the
owner's machine, and `docs/SINGING-VOICES.md` says how each one works.

| what gets said | what it means | do this | read |
|---|---|---|---|
| *"kuoroversio"*, *"tee tästä kuoro"* | several voices on a choir's parts | one clear lead, the others on parts with the same words | SINGING-VOICES.md, "A choir from a song's own parts" |
| *"alkuperäisillä sanoilla"*, *"biisin omilla lyriikoilla"* | the voices sing the song's real lyrics | only the song's own words, also where the original sings without words | SINGING-VOICES.md, "Singing the song's real lyrics" |
| *"iskulauseet"*, *"samanlainen setti"* | solos in each bank's own words, shared slogan words in the choir | the approved slogan recipe in `.local/RECIPES.md` | SINGING-VOICES.md, "Solos, with the choir on chosen words" |
| *"kuoro on sekava"*, *"laulavat eri juttuja"* | too many different words at once | one lead, everyone else on the same words | the same section |
| *"nielee loput"*, *"vokaalit katkeavat"*, *"pitää mieluummin laulaa loppuun"* | the last word of a line ends too early | sing it up to the next line | SINGING-VOICES.md, "Line ends" |
| *"töksäyttelee"*, *"sanoja pätkitään"* | silences between words where the original sings on | no rests inside a line; check for holes before handing over | SINGING-VOICES.md, "Words chopped inside a line" |
| *"ärrävika"*, *"r ei ole suomalainen"* | the engine has smoothed the roll out of the r | put the roll back on the finished voice, and measure it | SINGING-VOICES.md, "The Finnish r" |
| *"kuoron ulina taustalle"* | a hummed choir under everything | hum through the whole song, also between lines | SINGING-VOICES.md, "Words chopped inside a line" |
| *"missä musiikki on"* | the song's own music is missing | put the instrumental back; a cappella only on request | AGENTS.md "Never drop a song's own music from a render" |

## Trained singing voices

`docs/TRAINED-VOICES.md` is the method. `docs/SUNG-WORDS.md`,
`docs/VOICE-FAULTS.md`, `docs/SONG-ARRANGING.md` and `docs/SONG-MIXING.md` continue
it. The scripts are outside the package.

| what gets said | what it means | do this | read |
|---|---|---|---|
| *"tee sama tälle äänelle"*, *"ajettu paranneltuun muotoon"* | a voice should get everything the approved ones got | train, audit, then the finish, in that order | TRAINED-VOICES.md, "The order of work" |
| *"konsonantit hukassa"*, *"ei ole suomea"* | the raw model smears its consonants | run the finish for this voice | TRAINED-VOICES.md, "The audit every new voice must pass" |
| *"ääni pätkii"*, *"rikkonaista ääntä"* | the source has holes, or the line is out of range | the whole vocal as the source, then the casting | TRAINED-VOICES.md, "A healthy source" |
| *"taustalla rätisee"*, *"kummitus"* | the original singer leaks into the mix | nothing of the original's sound in the vocal | TRAINED-VOICES.md, "No trace of the original singer" |
| *"liian korkealta"*, *"liian matalalla"* | the line is outside the voice's good range | another key, another singer, or a part of its own | TRAINED-VOICES.md, "Range" |
| *"enemmän asennetta"*, *"terävöittää"* | the original's roughness is missing | the flutter and bite stage, stronger on wild | TRAINED-VOICES.md, "Attitude" |
| *"sanoista ei saa selvää"* | the words are lost in the conversion or under the band | find where they are lost, then repair the line or the consonants | SUNG-WORDS.md, "Keeping the words clear" and SUNG-WORDS.md, "Repairing consonants" |
| *"samaan biisiin omat sanat"* | the song with other words, still sung | whole spoken lines on one sung performance | SUNG-WORDS.md, "Giving a song new words" |
| *"ääni örisee"* | a take sung from an empty tune | map the growls, trade the take, mix again | VOICE-FAULTS.md, "A growl with no note in it" |
| *"ääni katkeaa"*, *"hyppää toiseen säkeeseen"* | a slip in the tune, or a change of take inside a word | mend the tune and sing the phrase as one take | VOICE-FAULTS.md, "One take for a phrase" |
| *"lopetus on vaisu"* | the last note slides down | hold the song's own last note, with the lift in the choir | VOICE-FAULTS.md, "The last note of a climax" |
| *"enemmän kuoroa"*, *"yhteislaulua"* | the lead is alone for too long | a second voice beside it, and the group on a few words | SONG-ARRANGING.md, "Singing together" |
| *"korjaa vain tämä kohta"* | the rest is approved and must stay | add the difference to the approved mix | SONG-MIXING.md, "Change an approved mix by adding to it" |

## How it should be sung

| what gets said | what it means | do this | read |
|---|---|---|---|
| *"sanat pitää oikeasti laulaa"*, *"ei saa katkoa tai pilkkoa"* | whole words, never cut or syllabified | a `fitted` or reciting strategy with `never_split` | WORKFLOWS "Tune a bank of generated voices", step 3 |
| *"melodisempi"*, *"mukailla alkuperäistä laulajaa"*, *"sana valikoituu sen mukaan miten se sopii"* | the word chosen by how its own melody fits the notes | `fitted` on both levels | WORKFLOWS "Tune a bank of generated voices", step 3 |
| *"sanat tulevat samassa järjestyksessä"* | the order repeats | not `sequence`: `fitted`, or `shuffled` for reciting | the same table |
| *"joululaulukaltainen resepti"*, *"pitkään laulettuja sanoja"* | long held words | the sung duet, `--swallow 2.6 <second>=2.05` | WORKFLOWS "Recipes by delivery", long held words |
| *"räppiä"*, *"dnb"*, *"ei lauleta vaan lausutaan"* | fast delivery, many words | the rap voices, no `--swallow` | WORKFLOWS "Recipes by delivery", rap |
| *"nopea ja ylävireinen"*, *"ei voi olla matala"* | do not slow or fold the voices down | the rap voices' shift cap of 12 | the same section |
| *"hitaammin laulettu"*, *"hitaampi biisi"* | the slow rap pace | `reading_speed` 1.0 / 1.15 | the pace table in that section |
| *"todella paljon sanoja ja nopeasti"* | the very fast pace, matched to the rapper | pace from the song's notes a second | the pace table in that section |
| *"lausua vahvasti muutamia sanoja"* | clear, emphatic reciting | the rap voices at the normal pace | the same section |
| *"niin laulua kuin nopeaa lausuntaa"*, *"se pitäisi tunnistaa"* | a song that both sings and recites | `--voices` (sung duet) plus `--recite-voices` (rap voices) | WORKFLOWS "A song that both sings and recites" |
| *"englanniksi"*, *"ei osaa erottaa englanniksi sanoja"* | the original is sung in English | `--language en` | WORKFLOWS "Slow rap down before singing it", words to notes |
| *"vihellys"*, *"jätä alkuperäinen"* | leave the original vocal in a stretch | `--keep-original "m:ss-m:ss"` from someone who has heard it | WORKFLOWS "Keep whistling" |

How fast a song is, for picking the pace: count the notes a second in
`work/<song>/analysis.json` over the vocal. About 3 to 4 is the slow pace, about
4 the normal one, 5 or more the very fast one.

## What went wrong

| what gets said | what it means | do this | read |
|---|---|---|---|
| *"katkoo sanoja"*, *"sana loppuu kesken"* | a word is cut, by the strategy or by the clip | check the strategy first, then the clip's own end against its source | WORKFLOWS "A word breaks, scratches or loses its ending" |
| *"skippaa paljon laulua"*, *"jättää laulamatta"* | gaps where the original sings | measure unsung time; check turns and kept ranges | WORKFLOWS "Work out why something sounds wrong" |
| *"rätisee"*, *"rouhii"* | scratch in unvoiced stretches | the restore in `render_segments`; do not switch engines | AGENTS.md "Most of these voices carry no pitch" |
| *"liian harvaan"*, *"liian tiheään"* | density | the level's knobs | WORKFLOWS "The words are too dense / too sparse" |
| *"tuo oli parempi"*, *"palauta"* | bring back the take before | `--rollback` | WORKFLOWS "Undo the last render" |

## What gets kept

| what gets said | what it means | do this |
|---|---|---|
| *"todella hyvä"*, *"tämä onnistui"* | a recipe approved by ear | keep the take with both levels' `.arr` logs and the seed under `.local/approved/<recipe>/`, save each bank's `bank.json` beside itself as `bank.json.approved`, and write the recipe into `.local/RECIPES.md` |
| *"tallennetaan profiiliksi"* | the recipe is the default for that kind of song from now on | the same, and never rewrite those `bank.json` files for another song: copy the bank instead |
| *"onko kaikki tallessa"* | is anything living only in scratch space or in one session | the code is in the repo, recipes in WORKFLOWS, real names and takes in `.local/` |

## Working on the repo

| what gets said | what it means |
|---|---|
| *"tee PR"* | branch, commit, push, open a pull request, and name its number |
| *"mergeä X"*, *"mergeä kaikki"* | permission for those pull requests now, and for nothing later. See CLAUDE.md |
| *"ei bankkien nimiä, biisejä tai sanoituksia"* | the privacy rule; scan against `.local/private-terms.txt` before pushing |
| *"auditoi"* | measure the docs against the rubric in `docs/AI-FIRST.md` and log an iteration there |
