"""Cut the words out of the recorded phrases, so they can be said in any order.

The bank is not a set of words. It is fourteen recorded phrases, and most of
them hold several words at once: tango+delta, bravo+tango+kilometer,
aah+calculator. That is why the singer sounds like a person rather than a
sampler, and it is also why the automation could only ever repeat what was
recorded. There is no clip of delta on its own, so "bravo delta" was not a
sequence the tool could produce at all.

It does not need one. build_bank already measured where every word starts
inside every clip, because stage 3 needs those boundaries to land syllables on
notes. The same numbers cut a phrase back into its words.

So a bare delta is a slice of tango+delta, and bravo delta is that slice
crossfaded onto the recorded bravo. Both are DERIVED: they carry the clip they
came from in their name, they are never written to disk over anything, and the
recorded phrase is always preferred where one exists, because a real recording
carries the singer's own transition between two words and a crossfade does not.

What this buys is that the arrangement layer can ask for any order of any
words, and get it.
"""

from __future__ import annotations

import dataclasses
import random
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import config
from .mapping import Plan, Unit, _crossfade

# Fade over a slice edge. Long enough to kill the click of cutting mid-phrase,
# short enough not to soften the consonant that starts a word.
SLICE_FADE_S = 0.006


def word_spans(unit: Unit) -> list[tuple[str, float, float]] | None:
    """(word, start, end) for each word in a clip, from its syllable bounds.

    Returns None when the clip does not carry enough information to be cut
    safely. That is the common case for a single-word clip and for anything
    whose boundaries were never measured, and in both cases the right answer is
    to leave the clip alone rather than guess where a word ends.
    """
    if len(unit.words) < 2:
        return None

    edges = [0.0] + list(unit.bounds_s) + [unit.duration_s]
    if len(edges) != unit.syllables + 1:
        return None

    spans: list[tuple[str, float, float]] = []
    at = 0
    for word in unit.words:
        length = config.WORD_SYLLABLES.get(word, 1)
        if at + length >= len(edges):
            return None
        spans.append((word, edges[at], edges[at + length]))
        at += length
    return spans


def _cut(unit: Unit, start_s: float, end_s: float,
         sr: int = config.SAMPLE_RATE) -> np.ndarray:
    lo = max(0, int(round(start_s * sr)))
    hi = min(unit.audio.shape[1], int(round(end_s * sr)))
    piece = np.array(unit.audio[:, lo:hi], dtype=np.float32)

    fade = min(int(SLICE_FADE_S * sr), piece.shape[1] // 2)
    if fade > 0:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        piece[:, :fade] *= ramp
        piece[:, -fade:] *= ramp[::-1]
    return piece


def slice_words(units: list[Unit], sr: int = config.SAMPLE_RATE) -> list[Unit]:
    """Every word that appears inside a multi-word clip, on its own.

    One slice per word occurrence, so a phrase holding tango+delta+tango gives
    two tango slices and one delta. They are worth keeping apart: they were
    sung at different points in the phrase and carry different pitch and
    attack, which is exactly the variety the bank is otherwise short of.
    """
    out: list[Unit] = []
    for unit in units:
        # Cutting the payoff pairing into words is how the payoff got lost:
        # the bare halves outnumbered the recording and won the peaks off it.
        if unit.is_shout_pairing:
            continue
        spans = word_spans(unit)
        if spans is None:
            continue

        at = 0
        for i, (word, start_s, end_s) in enumerate(spans):
            length = config.WORD_SYLLABLES.get(word, 1)
            audio = _cut(unit, start_s, end_s, sr)
            if audio.shape[1] < int(0.05 * sr):
                at += length
                continue

            pitches = unit.syllable_midi[at:at + length] or []
            known = [p for p in pitches if p is not None]
            inner = [round(b - start_s, 4)
                     for b in unit.bounds_s if start_s < b < end_s]

            out.append(Unit(
                name=f"{unit.name}#{i + 1}:{word}",
                words=[word],
                syllables=length,
                duration_s=audio.shape[1] / sr,
                midi=float(np.median(known)) if known else unit.midi,
                audio=audio,
                bounds_s=inner,
                syllable_midi=list(pitches),
            ))
            at += length
    return out


def join_words(parts: list[Unit], sr: int = config.SAMPLE_RATE) -> Unit | None:
    """Crossfade single words into one unit that says them in that order.

    The join is a crossfade, not a recorded transition, which is why a real
    clip of the same sequence always wins when one exists. What this is for is
    the sequences nobody ever sang: bravo delta, eee bravo, delta kilometer.
    """
    parts = [p for p in parts if p.audio.shape[1] > 0]
    if not parts:
        return None
    if len(parts) == 1:
        return parts[0]

    audio = parts[0].audio
    bounds = list(parts[0].bounds_s)
    running = parts[0].duration_s

    for nxt in parts[1:]:
        bounds.append(round(running, 4))
        bounds.extend(round(running + b, 4) for b in nxt.bounds_s)
        audio = _crossfade(audio, nxt.audio, sr)
        running += nxt.duration_s - config.COMPOSE_CROSSFADE_S

    known = [p for part in parts for p in part.syllable_midi if p is not None]
    duration_s = audio.shape[1] / sr
    return Unit(
        name="joined:" + "+".join(p.name for p in parts),
        words=[w for p in parts for w in p.words],
        syllables=sum(p.syllables for p in parts),
        duration_s=duration_s,
        midi=float(np.median(known)) if known else parts[0].midi,
        audio=audio,
        bounds_s=[b for b in bounds if 0.0 < b < duration_s],
        syllable_midi=[p for part in parts for p in part.syllable_midi],
    )


def label_of(words: list[str]) -> str:
    return "+".join(words)


def index_by_word(units: list[Unit]) -> dict[str, list[Unit]]:
    """Single-word units, grouped by which word they say."""
    out: dict[str, list[Unit]] = {}
    for u in units:
        if len(u.words) == 1:
            out.setdefault(u.words[0], []).append(u)
    return out


# ---------------------------------------------------------------------------
# Levels
# ---------------------------------------------------------------------------

def level_params(level: str) -> dict:
    if level not in config.PLAY_LEVELS:
        raise ValueError(
            f"unknown playfulness level {level!r}.\n"
            f"    Expected one of: {', '.join(sorted(config.PLAY_LEVELS))}.\n"
            "    Levels are defined in the PLAYFULNESS block of config.py."
        )
    return dict(config.PLAY_LEVELS[level])


def required_words() -> tuple[str, ...]:
    """Words every song must contain."""
    named = getattr(config, "PLAY_REQUIRED_WORDS", None)
    return tuple(named) if named else tuple(config.WORD_SYLLABLES)


# ---------------------------------------------------------------------------
# Inventing orders nobody recorded
# ---------------------------------------------------------------------------

def _combo_shapes(words: list[str], shout: str | None) -> list[list[str]]:
    """The word orders worth trying, as shapes rather than every permutation.

    Six words permute into hundreds of sequences, almost all of them the same
    joke told at different lengths. These are the shapes that actually differ:
    two short words either way round, the shout leading into something, and a
    long word crowning a pair.
    """
    short = [w for w in words if config.WORD_SYLLABLES.get(w, 1) <= 2 and w != shout]
    long = [w for w in words if config.WORD_SYLLABLES.get(w, 1) > 2 and w != shout]

    shapes: list[list[str]] = []
    for a in short:
        for b in short:
            if a != b:
                shapes.append([a, b])
    if shout:
        shapes.extend([shout, w] for w in short + long)
    for a in short:
        for b in long:
            shapes.append([a, b])
    for a in short:
        for b in short:
            for c in long:
                if a != b:
                    shapes.append([a, b, c])
    return shapes


def invent_units(by_word: dict[str, list[Unit]], how_many: int,
                 rng, existing: set[str]) -> list[Unit]:
    """Build word orders the bank never recorded.

    Sampled rather than exhaustive, and seeded, so a run makes a handful of new
    sequences and the next run makes different ones. Anything the bank already
    has as a real recording is skipped: a crossfade cannot improve on the
    singer's own transition between two words.
    """
    if how_many <= 0 or not by_word:
        return []

    shout = config.SHOUT_WORDS[0] if config.SHOUT_WORDS else None
    shapes = [s for s in _combo_shapes(sorted(by_word), shout)
              if label_of(s) not in existing and all(w in by_word for w in s)]
    if not shapes:
        return []

    rng.shuffle(shapes)
    out: list[Unit] = []
    for shape in shapes[:how_many]:
        parts = [rng.choice(by_word[w]) for w in shape]
        joined = join_words(parts)
        if joined is not None:
            joined.name = "invented:" + label_of(shape) + f":{len(out) + 1}"
            out.append(joined)
    return out


def enrich(units: list[Unit], level: str, rng, split: bool = True) -> list[Unit]:
    """The pool the planner gets to choose from, for one run.

    Recorded clips first and always: they are the reason this sounds like a
    person. The slices and the invented orders are what let the automation say
    something that was never recorded, and they win a slot only when they fit
    it better than anything real.
    """
    from .mapping import compose_words

    if not split:
        # Nothing derived at all. Slices, spellings and invented orders are
        # every way this module has of cutting a clip up or gluing pieces
        # together, and a bank of spoken names wants none of them: half a name
        # is not a shorter name, and two names crossfaded is neither.
        return list(units)

    params = level_params(level)
    if not params["slice_words"]:
        return [u for u in units if u.is_word_like] or list(units)

    # Cut everything into its parts first. A clip of whole words gives words; a
    # clip of syllables gives syllables, which is what spelling needs.
    slices = slice_words(units)

    # Spell whole words out of loose syllables. compose_words wants single
    # syllables as units of their own, which is exactly what slicing a syllable
    # clip produces, so a hand-cut "pas ka" reaches every word using pas or ka.
    spelled = compose_words(units + slices)

    pool = list(units) + slices + spelled

    # Invent from WORDS only. Built from every single-token unit it also
    # reached for syllables, and every order containing one was then thrown
    # away as unsingable, so the whole invention budget went nowhere.
    by_word = index_by_word([u for u in pool if u.is_word_like])
    existing = {u.label for u in units}
    pool.extend(invent_units(by_word, int(params["invent_combos"]), rng, existing))

    # Only whole words get sung. The syllables did their job by spelling.
    singable = [u for u in pool if u.is_word_like]
    return singable or pool


# ---------------------------------------------------------------------------
# The arrangement: what gets sung where, written so a person can read and edit it
# ---------------------------------------------------------------------------

@dataclass
class Line:
    """One placement, as it appears in the log."""
    phrase: int
    onset_s: float
    n_slots: int
    words: list[str]
    take: str | None = None
    span_s: float | None = None

    @property
    def label(self) -> str:
        return label_of(self.words)


@dataclass
class Arrangement:
    song: str
    bank: str
    level: str
    seed: int
    lines: list[Line] = dataclasses.field(default_factory=list)
    # Notes per bank syllable when the slots were swallowed (--swallow), None
    # when they were not. The lines are laid over that grid, so replay needs
    # the same one; cli refuses a replay on any other.
    swallow: float | None = None
    # The --swallow words that grid came from, so a refused replay can say
    # what to pass rather than a notes figure --swallow does not take.
    swallow_words: float | None = None
    # The --keep-original ranges the take was made with, in seconds, or None.
    # They decide which slots existed, so a replay brings them back with it.
    keep: list[tuple[float, float]] | None = None

    def words_used(self) -> set[str]:
        return {w for line in self.lines for w in line.words}

    def missing(self) -> list[str]:
        return [w for w in required_words() if w not in self.words_used()]

    def has_pairing(self) -> bool:
        """Whether the shout runs into the payoff anywhere in this song."""
        return any(a in config.SHOUT_WORDS and b in config.CLIMAX_WORDS
                   for line in self.lines
                   for a, b in zip(line.words, line.words[1:]))


def clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:05.2f}"


def unclock(text: str) -> float:
    """Seconds from m:ss.ss. Signed, because int("-0") is 0.

    A leading minus on a zero minute vanished, so "-0:05.00" read as +5s and a
    line meant to be before the song silently landed five seconds into it.
    """
    text = text.strip()
    sign = -1.0 if text.startswith("-") else 1.0
    minutes, _, seconds = text.lstrip("+-").partition(":")
    return sign * (int(minutes or 0) * 60 + float(seconds or 0))


def describe(plan, song: str, bank: str, level: str, seed: int) -> Arrangement:
    """Read an arrangement out of a finished plan."""
    return Arrangement(song=song, bank=bank, level=level, seed=seed, lines=[
        Line(phrase=p.phrase, onset_s=round(p.onset_s, 3), n_slots=p.n_slots,
             words=list(p.unit.words), take=p.unit.name,
             span_s=round(p.slot_span_s, 3))
        for p in plan.placements
    ])


HEADER = """# SongGenerator arrangement
#   song    {song}
#   bank    {bank}
#   level   {level}
#   seed    {seed}
#
# What gets sung, in song order. Edit it and feed it back with
#     song-generator.exe <song> --arrangement <this file>
#
#   at      when it starts. The song decides the slots; this locates the line.
#   x<n>    how many melody slots it covers.
#   =<s>    how long it is given, in seconds. Optional; omit it and the slots
#           decide. Present because a word may be held across a leftover slot,
#           which widens the span without adding a note.
#   words   what is sung there, in order. This is the part to edit.
#   [take]  which recording. Delete it and the best fit is chosen for you, or
#           the words are built out of slices if nothing recorded says them.
#
# Words available: {vocabulary}
# Every song must contain: {required}
"""


def render_text(arr: Arrangement) -> str:
    out = [HEADER.format(song=arr.song, bank=arr.bank, level=arr.level, seed=arr.seed,
                         vocabulary=", ".join(sorted(config.WORD_SYLLABLES)),
                         required=", ".join(required_words()))]
    if arr.swallow is not None:
        # After the header rather than inside it, so a log made without
        # --swallow reads exactly as every log before this line existed.
        words = ("" if arr.swallow_words is None
                 else f" from {arr.swallow_words:g} words")
        # Written in full: rebuilt from a rounded figure, round(n / per)
        # could land a phrase near a half on the other side and move a slot.
        out.append(f"#   swallow {arr.swallow!r}{words}")
    if arr.keep:
        # To the microsecond, fixed-point: rounded to hundredths an edge could
        # move past a slot's end and a replay cut a different set of slots,
        # and repr turns a tiny value into 1e-05, which splits on its minus.
        out.append("#   keep    " + ",".join(f"{s:.6f}-{e:.6f}" for s, e in arr.keep))
    phrase = None
    for line in arr.lines:
        if line.phrase != phrase:
            phrase = line.phrase
            out.append(f"{chr(10)}phrase {phrase}")
        words = " ".join(line.words)
        take = f"  [{line.take}]" if line.take else ""
        span = f" ={line.span_s:.2f}" if line.span_s is not None else ""
        out.append(f"  {clock(line.onset_s):>8}  x{line.n_slots:<2}{span:<7} {words:<32}{take}")
    return "\n".join(out) + "\n"


class ArrangementError(RuntimeError):
    pass


def parse_text(text: str, bank_words: set[str] | None = None) -> Arrangement:
    """Read an arrangement file back, including one edited by hand.

    Deliberately forgiving about spacing and about a missing take, and strict
    about anything that would change what is sung without saying so: an unknown
    word, or a slot count that is not a number. A typo that silently dropped a
    word would be the worst possible failure here, because the result would
    still play.

    An arrangement belongs to a bank, and the bank decides what words exist,
    so bank_words is the words the bank being replayed actually holds. A bank
    cut with build_bank --raw calls every unit "raw", which no vocabulary
    has, and without this its own log could not be read back. The check is
    the union of the bank's words and the vocabulary, not a replacement: a
    vocabulary word the bank never recorded can still be spelled from slices
    at realise time, and refusing it here would close the hand-editing door
    the format exists for. None keeps the vocabulary-only check.
    """
    known = set(config.WORD_SYLLABLES)
    if bank_words:
        known |= set(bank_words)
    meta = {"song": "", "bank": "", "level": config.PLAY_DEFAULT_LEVEL, "seed": "0",
            "swallow": "", "keep": ""}
    # Where each header was read, so a refusal can name its line like every
    # other refusal in this parser does.
    meta_lines: dict[str, int] = {}
    lines: list[Line] = []
    phrase = 0

    for number, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            parts = stripped.lstrip("# ").split(None, 1)
            if len(parts) == 2 and parts[0] in meta:
                meta[parts[0]] = parts[1].strip()
                meta_lines[parts[0]] = number
            continue
        if stripped.startswith("phrase "):
            try:
                phrase = int(stripped.split()[1])
            except (IndexError, ValueError) as exc:
                raise ArrangementError(f"line {number}: cannot read phrase number: {raw!r}") from exc
            continue

        take = None
        if "[" in stripped and stripped.rstrip().endswith("]"):
            stripped, _, rest = stripped.partition("[")
            take = rest.rstrip("]").strip() or None

        fields = stripped.split()
        if len(fields) < 3 or not fields[1].startswith("x"):
            raise ArrangementError(
                f"line {number}: expected '<at>  x<slots>  <words>', got {raw!r}")
        try:
            onset_s = unclock(fields[0])
            n_slots = int(fields[1][1:])
        except ValueError as exc:
            raise ArrangementError(f"line {number}: {exc} in {raw!r}") from exc

        # Hand-editable means hand-mistakeable. Each of these produces a
        # placement that plays and is wrong, which is worse than a stop.
        if n_slots < 1:
            raise ArrangementError(
                f"line {number}: x{n_slots} covers no slots. A placement needs "
                "at least one.")
        if onset_s < 0:
            raise ArrangementError(
                f"line {number}: {clock(onset_s)} is before the song starts.")

        rest_fields = fields[2:]
        span_s = None
        if rest_fields and rest_fields[0].startswith("="):
            try:
                span_s = float(rest_fields[0][1:])
            except ValueError as exc:
                raise ArrangementError(
                    f"line {number}: cannot read the span in {raw!r}") from exc
            if span_s <= 0:
                raise ArrangementError(
                    f"line {number}: a span of {span_s} gives the words no time "
                    "to sound. Omit it and the slots decide.")
            rest_fields = rest_fields[1:]

        words = rest_fields
        unknown = [w for w in words if w not in known]
        if unknown:
            raise ArrangementError(
                f"line {number}: not words in this bank: {', '.join(unknown)}."
                f" Available: {', '.join(sorted(known))}")
        if not words:
            raise ArrangementError(f"line {number}: no words given")

        lines.append(Line(phrase, onset_s, n_slots, words, take, span_s))

    if not lines:
        raise ArrangementError("no placements in this arrangement")
    # A file with no seed header reads as seed 0: the meta table above supplies
    # "0" as the default, so a hand-written file need not carry one. A header
    # that is present and unreadable is different. Replay rebuilds the pool of
    # slices and invented orders from this number, so substituting a default
    # would play a different arrangement under the same filename and say
    # nothing, which is exactly the failure this parser exists to refuse.
    # Only ValueError is possible here: every meta value is a string, either
    # the default or a stripped header field, so int() cannot see a TypeError.
    try:
        seed = int(meta["seed"])
    except ValueError as exc:
        raise ArrangementError(
            f"line {meta_lines['seed']}: cannot read the seed "
            f"{meta['seed']!r}. Replay rebuilds its pool from this number, so "
            "guessing one would play a different arrangement than this file "
            "records.") from exc
    swallow = swallow_words = None
    if meta["swallow"]:
        try:
            fields = meta["swallow"].split()
            swallow = float(fields[0])
            if len(fields) >= 3 and fields[1] == "from":
                swallow_words = float(fields[2])
        except (ValueError, IndexError) as exc:
            raise ArrangementError(
                f"line {meta_lines['swallow']}: cannot read the swallow "
                f"{meta['swallow']!r}. It records the grid the lines were laid "
                "over, and replay refuses any other.") from exc
    keep = None
    if meta["keep"]:
        # Read by the parser --keep-original uses, so a hand-edited header is
        # held to the same rules: in order, merged, forwards, finite.
        from .keep import KeepError, parse_ranges

        try:
            keep = parse_ranges(meta["keep"])
        except KeepError as exc:
            raise ArrangementError(
                f"line {meta_lines['keep']}: cannot read the kept ranges "
                f"{meta['keep']!r} ({exc}). They decide which slots the lines"
                " were laid over, so replay cannot guess them.") from exc
    return Arrangement(meta["song"], meta["bank"], meta["level"], seed, lines,
                       swallow, swallow_words, keep)


def unit_for(words: list[str], pool: list[Unit], by_word: dict[str, list[Unit]],
             take: str | None = None) -> Unit | None:
    """The best unit that says these words, built from slices if need be.

    This is what makes the format two-way. A person can write a sequence nobody
    recorded and nobody generated, and it is assembled on the spot out of the
    words the bank does have.
    """
    if take:
        for u in pool:
            if u.name == take:
                return u
        # Falling through to the best fit is right when no take was asked for,
        # and wrong when one was and is gone: the arrangement then plays a
        # different clip while claiming to be that take.
        raise ArrangementError(
            f"no clip named {take!r} in this bank."
            " Delete the [take] from that line to let the best fit be"
            " chosen, or check the bank is the one the arrangement names.")
    wanted = label_of(words)
    exact = [u for u in pool if u.label == wanted]
    if exact:
        # Longest first: prefer a real recording of the whole sequence.
        return max(exact, key=lambda u: (not u.name.startswith(("invented:", "joined:")),
                                         u.duration_s))
    parts = []
    for w in words:
        if w not in by_word or not by_word[w]:
            return None
        parts.append(by_word[w][0])
    return join_words(parts)


# ---------------------------------------------------------------------------
# Building one, and getting it back
# ---------------------------------------------------------------------------

def build(slots, units: list[Unit], level: str, seed: int,
          song: str = "", bank: str = "",
          bank_dir: Path | None = None,
          sings=None, wanted: set[str] | None = None,
          pairing: bool = True) -> tuple[Plan, Arrangement, int]:
    """One arrangement, redrawn until it says every required word.

    Coverage is checked after the fact rather than forced during planning,
    because forcing a word into a slot it does not fit is audibly worse than
    the missing word was. Redrawing is cheap: nothing has been rendered yet.

    Returns the plan, its description, and how many draws it took. The seed
    that survived is recorded in the description, so a run stays reproducible
    from the number it printed.

    bank_dir is where the clips being sung actually live, so a bank.json
    there can pick the strategy per level and lean its parameters. None, or
    a directory with no bank.json, is the behaviour every bank had before
    banks could declare anything.

    sings, when given, says which placements will actually be heard: a
    callable taking a placement. --voices arranges every voice over the whole
    song and keeps each one's placements inside its own turns, and
    --keep-original drops any word that would sound inside a kept range, so
    coverage judged on the whole plan was met at the first draw while the
    words that met it were never heard. Judged on the placements that will
    sing, the redraws and the relaxing of preferences below work on the
    coverage that matters. The plan returned is still the whole one; the
    caller drops what does not sing.

    wanted and pairing narrow what counts as covered, for a voice whose
    turns are one of several: the words the voices before it have already
    said need not be said again, and neither does the pairing once one of
    them has it. Asking every voice for every word in its own turns made a
    voice with one short turn spend every draw and relax every preference.
    """
    from . import banks
    from .mapping import plan_fitted, plan_sequence, plan_words

    if not units:
        raise ArrangementError(
            "the bank holds no usable clips, so there is nothing to sing."
            " Check the bank directory and that build_bank has been run over it."
        )

    strategy = "arranged" if bank_dir is None else banks.strategy_for(bank_dir, level)
    # The bank_dir test is not redundant: a strategy other than "arranged" can
    # only come from a bank that declared one, so this says in code what the
    # line above says in logic.
    if strategy in ("sequence", "shuffled") and bank_dir is not None:
        # Nothing to redraw: the sequence has no draws in it, and there are
        # no required words because the order IS the content. One plan, and
        # it is the plan. Described the same way as any other, so the .arr
        # log reads identically and replay keeps working.
        # Pace is a property of the bank, not of the song: how fast a voice
        # reads is a fact about that recording, and a busy melody would
        # otherwise decide it.
        speed = float(banks.overrides_for(bank_dir, level).get("reading_speed", 1.0))
        order = units
        if strategy == "shuffled":
            # Shuffled from the canonical order, not from whatever order the
            # bank happened to load in. plan_sequence sorts by (variant, name)
            # and a sequence take survives words.json being rewritten or a
            # clip being added; drawing from load_bank's order instead would
            # have made the seed one input among several, so "same seed, same
            # take" held only while that file's key order did.
            order = sorted(units, key=lambda u: (u.variant, u.name))
            # The level is part of the draw. cli resolves one seed for the
            # run and hands it to every level, so a bank reciting shuffled at
            # both levels drew the same order twice and wrote two identical
            # files, which is the exact failure this strategy exists to fix,
            # reappearing the moment somebody passed --seed.
            random.Random(f"{seed}:{level}").shuffle(order)
        plan = plan_sequence(slots, order, reading_speed=speed,
                             split=not banks.never_split(bank_dir),
                             keep_order=strategy == "shuffled")
        return (_stamp_cap(plan, bank_dir),
                describe(plan, song, bank, level, seed), 1)

    if strategy == "fitted" and bank_dir is not None:
        # Whole words chosen by fit. Like reciting there is nothing to
        # redraw: no clip is cut, so coverage cannot be bought by cutting,
        # and the take is the one plan. The draw is seeded per level for the
        # reason shuffled's is: one seed reaches both levels.
        params = level_params(level)
        params.update(banks.overrides_for(bank_dir, level))
        cap = banks.shift_cap(bank_dir)
        plan = plan_fitted(slots, units, random.Random(f"{seed}:{level}"),
                           play=params,
                           reading_speed=float(params.get("reading_speed", 1.0)),
                           split=not banks.never_split(bank_dir),
                           shift_cap=cap, keep=sings)
        shape_voice(plan, bank_dir)
        return (_stamp_cap(plan, bank_dir, cap),
                describe(plan, song, bank, level, seed), 1)

    whole = banks.never_split(bank_dir)
    params = level_params(level)
    if bank_dir is not None:
        # Merged onto the copy level_params returned, never onto
        # config.PLAY_LEVELS itself: batch renders many songs in one process,
        # so a write into the module dict would leak this bank's taste into
        # every later song.
        params.update(banks.overrides_for(bank_dir, level))
    wanted = set(required_words()) if wanted is None else set(wanted)
    tries = max(1, int(config.PLAY_COVERAGE_TRIES))

    # A word no clip contains cannot be found by redrawing, and spending the
    # whole budget looking for it hides the ones that a redraw WOULD have
    # found. Narrow the target to what the bank can actually say, and report
    # the rest as missing from the bank rather than from this arrangement.
    sayable = {w for u in units for w in u.words}
    wanted &= sayable

    # The pairing counts as coverage, not as an aesthetic preference. It is the
    # one thing the bank is built around, and a song without it anywhere reads
    # as a song missing its payoff rather than as a song that varied.
    possible = pairing and any(u.is_shout_pairing for u in units)

    def scored(arrangement) -> tuple[int, int]:
        return (len(wanted & arrangement.words_used()),
                int(arrangement.has_pairing()))

    best = None
    # Read once. banks._declared has no cache, so asking inside the loop
    # re-read, re-parsed and re-validated bank.json on every redraw and again
    # when the plan was stamped: a dozen times per level, per song, for a
    # value that cannot change mid-loop. It also meant a malformed file was
    # refused from inside the loop, after planning work, rather than before
    # the first draw.
    cap = banks.shift_cap(bank_dir)

    for attempt in range(tries):
        this_seed = seed + attempt

        # Coverage is a rule; how often each kind of word should be heard is a
        # preference. When a redraw alone cannot find a required word, it is
        # usually the preferences holding it out, so they give way rather than
        # the rule. A long word charged for being long is exactly the case.
        drawing = dict(params)
        if attempt >= tries // 2:
            relax = 0.0 if attempt >= (3 * tries) // 4 else 0.5
            for knob in ("crown_cost", "extra_cost", "shout_cost", "core_bonus",
                         "slice_cost", "joined_cost", "spelled_cost"):
                drawing[knob] = float(drawing.get(knob, 0.0)) * relax

        pool = enrich(units, level, random.Random(this_seed), split=not whole)
        plan = plan_words(slots, pool, seed=this_seed,
                          play=None if level == "off" else drawing,
                          shift_cap=cap)
        if whole:
            # Marked after planning rather than threaded through plan_words,
            # which every bank shares. The planner's job is which clip goes
            # where; whether that clip may be taken apart to sound is the
            # bank's business, and build_segments is where it is read. The
            # target pins the whole clip to the time plan_words actually gave
            # it, so it is fitted to its span rather than ringing over the
            # next word at natural length.
            for placement in plan.placements:
                placement.split = False
                placement.target_s = placement.play_s
        arrangement = describe(plan, song, bank, level, this_seed)
        judged = arrangement if sings is None else describe(
            Plan(placements=[p for p in plan.placements if sings(p)]),
            song, bank, level, this_seed)

        covered = wanted <= judged.words_used()
        paired = judged.has_pairing() or not possible
        if covered and paired:
            shape_voice(plan, bank_dir)
            return _stamp_cap(plan, bank_dir, cap), arrangement, attempt + 1
        if best is None or scored(judged) > best[0]:
            best = (scored(judged), plan, arrangement, attempt + 1)

    # tries is clamped to at least one, so the loop ran and recorded a best.
    assert best is not None
    _, plan, arrangement, draws = best
    shape_voice(plan, bank_dir)
    return _stamp_cap(plan, bank_dir, cap), arrangement, draws


def unreachable_words(units: list[Unit]) -> list[str]:
    """Required words no clip in this bank contains.

    Worth separating from "this draw missed one": no number of redraws fixes a
    word that was never recorded, and reporting them the same way makes a bank
    problem look like bad luck.
    """
    sayable = {w for u in units for w in u.words}
    return sorted(set(required_words()) - sayable)


def shape_voice(plan, bank_dir) -> None:
    """What the bank declares about how its voice sings a line, applied to a
    finished plan: the octave chosen per phrase, then the legato holds."""
    from . import banks
    from .mapping import fold_phrases

    if bank_dir is not None and banks.fold_by_phrase(bank_dir):
        fold_phrases(plan.placements)
    join_legato(plan, bank_dir)


def join_legato(plan, bank_dir) -> None:
    """Hold each word into the next wherever the original did not rest.

    Wherever the gap between the last note under one placement and the first
    under the next is no longer than LEGATO_REST_S, whatever phrase numbers
    they carry: group_phrases also cuts a long line at PHRASE_MAX_S where the
    singer never paused, and a gap left there broke a line she sang through.
    The held syllable ends where the next word starts, so nothing overlaps.
    """
    from . import banks

    if bank_dir is None or not banks.legato(bank_dir):
        return
    for a, b in zip(plan.placements, plan.placements[1:]):
        if not (a.slots and b.slots):
            continue
        rest = b.slots[0].onset_s - a.slots[-1].offset_s
        if rest <= config.LEGATO_REST_S and b.onset_s > a.onset_s:
            a.hold_to_s = b.onset_s - a.onset_s


def _stamp_cap(plan, bank_dir, cap=None):
    """Carry the bank's shift cap onto every placement it made.

    Set here rather than by the caller, because every plan this module
    returns already knows its bank and the CLI's copy did not: a plan built
    by anything else rendered at the global cap, and each rendering-time
    consumer had to be found by hand, which is how two of the three were
    missed. See banks.shift_cap.
    """
    from . import banks

    if cap is None:
        cap = banks.shift_cap(bank_dir)
    for placement in plan.placements:
        placement.shift_cap = cap
    return plan


def realise(arrangement: Arrangement, slots, units: list[Unit],
            bank_dir: Path | None = None) -> Plan:
    """Turn a description back into a plan, exactly.

    Placements are rebuilt from the file rather than replanned, so an edited
    arrangement produces what it says and nothing else. An arranged bank's
    line is anchored to the slot nearest the time it records, and a line that
    cannot be anchored is refused by name, since a silently misaligned word is
    worse than a stop.

    A recitation is anchored differently, because its onsets are not slot
    onsets to begin with: mapping.recite lays the units out again at the
    cursor's pace, in the order the file gives them. So for a recitation the
    words and their order are what an edit changes; the time, the slot count
    and the span are re-derived from the bank's pace, and editing those
    columns does nothing. That is what the file's own header says to edit
    anyway, and it is the same reason never_split and reading_speed are not
    read back either.

    bank_dir is the same argument build takes: where the bank's declaration
    lives. The .arr file records what was placed where and deliberately not
    how the bank behaves -- never_split, the strategy, reading_speed -- because
    those are properties of the bank, and a second copy per file could
    disagree with the first. They are re-derived here through the same
    resolution build uses, so replaying a sequence bank's own log keeps its
    clips whole and keeps their pace instead of re-pitching them per syllable
    and cutting them to their slots.
    """
    from . import banks
    from .mapping import Placement, recite, sing_fitted

    whole = banks.never_split(bank_dir)
    recited = False
    fitted = (bank_dir is not None
              and banks.strategy_for(bank_dir, arrangement.level) == "fitted")
    speed = 1.0
    if fitted:
        speed = banks.deliverable_speed(
            banks.overrides_for(bank_dir, arrangement.level)
            .get("reading_speed", 1.0))
    # Both reciting strategies replay by reciting. "shuffled" differs from
    # "sequence" only in the order the units were drawn in, and the log
    # already names them in that order, so replay has nothing to re-draw.
    # Reading this as "sequence" alone sent a shuffled take down the arranged
    # path, where clips are fitted to their notes by stretching: the replay of
    # a take whose whole point is that nothing is stretched came back
    # stretched.
    if (bank_dir is not None
            and banks.strategy_for(bank_dir, arrangement.level)
            in ("sequence", "shuffled")):
        recited = True
        # Bounded exactly as plan_sequence bounds it, so a replayed target
        # is the target the original plan carried.
        speed = banks.deliverable_speed(
            banks.overrides_for(bank_dir, arrangement.level)
            .get("reading_speed", 1.0))

    # Rebuild the pool the run had, not merely the recorded clips. A take can
    # be a word cut out of a phrase, a word spelled from syllables, or an order
    # nobody sang, and none of those exist until enrichment makes them. Looking
    # for such a name in the recordings alone found nothing and quietly
    # substituted a different take, so a replay was not the arrangement it
    # claimed to be. The file records the level and the seed precisely so the
    # same pool can be built again. For a never_split bank there is nothing
    # derived to rebuild, and slicing here would cut the very clips the
    # setting exists to keep whole.
    pool = list(units)
    if arrangement.level in config.PLAY_LEVELS:
        pool = enrich(units, arrangement.level, random.Random(arrangement.seed),
                      split=not whole)
    if not whole and not any("#" in u.name for u in pool):
        pool = pool + slice_words(units)
    by_word = index_by_word(pool)

    if recited or fitted:
        # A recitation keeps the delivery's own rhythm: each word follows the
        # last by RECITE_WORD_GAP_S rather than waiting for the next note. So
        # the time in the file is not any slot's onset, and rebuilding a line
        # by anchoring it to the nearest slot picked a different slot than the
        # one the word was placed on -- the replay came back a fraction early
        # and on the wrong note.
        #
        # The times are re-derived by running the placement rule again over
        # the units the file names, exactly as never_split and reading_speed
        # are re-derived rather than read back. The file says which clips, in
        # what order; when they sound follows from that and from the bank's
        # pace, and one rule owns it.
        chosen = []
        for line in arrangement.lines:
            unit = unit_for(line.words, pool, by_word, line.take)
            if unit is None:
                # A never_split bank has no slices to fall back on, so saying
                # none exist would blame the wrong thing; a sequence bank that
                # does split has them, and the arranged path's wording applies.
                slices = ("." if whole
                          else " and no slices exist for all of them.")
                raise ArrangementError(
                    f"{clock(line.onset_s)}: cannot say "
                    f"{' '.join(line.words)!r} with this bank. No clip holds "
                    f"those words{slices}")
            chosen.append(unit)

        # A fitted take lands each word on a note, but which note follows
        # from where the word before it stopped sounding, so it is rebuilt by
        # its own placement rule over the named words, the same way.
        if fitted:
            plan = sing_fitted(
                slots, lambda _f, _i, k: chosen[k] if k < len(chosen) else None,
                speed, split=not whole)
        else:
            plan = recite(slots, lambda k: chosen[k] if k < len(chosen) else None,
                          speed, split=not whole)
        if len(plan.placements) != len(chosen):
            # Silently dropping the tail would hand back a shorter song that
            # still claimed to be this arrangement.
            raise ArrangementError(
                f"this song has room for {len(plan.placements)} of the "
                f"{len(chosen)} lines in this arrangement. It was written for "
                "a different song, or the analysis has changed.")
        if fitted:
            shape_voice(plan, bank_dir)
            return _stamp_cap(plan, bank_dir)
        return plan

    plan = Plan(slots_total=len(slots))
    for line in arrangement.lines:
        start = min(range(len(slots)),
                    key=lambda i: abs(slots[i].onset_s - line.onset_s), default=None)
        if start is None:
            raise ArrangementError("this song has no slots to place words on")

        # Never past the end of the phrase the line starts in. Slicing forward
        # by a slot count alone let a long unit reach into the next phrase,
        # which is the one thing PHRASE_GAP_S exists to prevent: a word held
        # across a gap the original singer left empty.
        phrase = slots[start].phrase
        covered = []
        for slot in slots[start:start + max(1, line.n_slots)]:
            if slot.phrase != phrase:
                break
            covered.append(slot)
        if not covered:
            raise ArrangementError(
                f"{clock(line.onset_s)}: no slots there. This arrangement was "
                "written for a different song, or the analysis has changed.")

        unit = unit_for(line.words, pool, by_word, line.take)
        if unit is None:
            raise ArrangementError(
                f"{clock(line.onset_s)}: cannot say {' '.join(line.words)!r} with "
                f"this bank. No clip holds those words and no slices exist for "
                f"all of them.")

        # A unit lands on one slot per syllable. It may COVER more than that:
        # the odd-slot policy holds the last word across a leftover slot, which
        # widens the span without giving the word another note to sing. Taking
        # slots from n_slots rebuilt that as an extra landing note, so a
        # replayed arrangement rang for a different length than the original.
        landing = covered[:max(1, unit.syllables)]
        # The span is recorded rather than derived. merge_last widens a
        # placement to swallow a leftover slot without giving the word another
        # note, so the span cannot be rebuilt from the slot count alone, and a
        # replay that derived it cut a word short by over a second.
        span_s = line.span_s if line.span_s is not None else (
            covered[-1].offset_s - covered[0].onset_s)
        # A recited placement's duration is the bank's pace, not the slots'.
        target = unit.duration_s / speed if recited else None
        plan.placements.append(Placement(
            unit=unit,
            onset_s=covered[0].onset_s,
            slot_span_s=span_s,
            play_s=unit.duration_s if target is None else target,
            n_slots=len(covered),
            phrase=covered[0].phrase,
            slots=list(landing),
            split=not whole,
            target_s=target,
        ))
        plan.slots_used += len(covered)

    # Nothing runs into what follows, and nothing rings past the span it was
    # given. The planner truncates on both, and a replay that set play_s to the
    # whole clip let a four second unit sound where a 1.3 second one was
    # planned, which is not the arrangement the file describes. A placement
    # that carries a target is exempt: its planner's cursor already kept it
    # clear of its neighbours, and clamping it here would cut the word the
    # file exists to preserve.
    for placement in plan.placements:
        if placement.target_s is None:
            placement.play_s = min(placement.play_s, placement.slot_span_s)
    for a, b in zip(plan.placements, plan.placements[1:]):
        if a.target_s is None:
            a.play_s = min(a.play_s, max(0.0, b.onset_s - a.onset_s))
    if whole:
        # The whole clip is fitted to the time the plan gives it, the same
        # marking build applies after plan_words.
        for placement in plan.placements:
            if placement.target_s is None:
                placement.target_s = placement.play_s
    shape_voice(plan, bank_dir)
    return _stamp_cap(plan, bank_dir)


def log_path(work: Path, level: str, seed: int) -> Path:
    return Path(work) / config.PLAY_LOG_DIR / f"{seed}-{level}.arr"


def save(arrangement: Arrangement, work: Path) -> Path:
    path = log_path(work, arrangement.level, arrangement.seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_text(arrangement), encoding="utf-8")
    return path


def load(path: Path, bank_words: set[str] | None = None) -> Arrangement:
    """Read an arrangement file. bank_words is what parse_text takes: the
    words the bank being replayed holds, so its own log reads back whatever
    the vocabulary thinks of them."""
    path = Path(path)
    if not path.is_file():
        raise ArrangementError(f"{path} not found")
    return parse_text(path.read_text(encoding="utf-8"), bank_words)
