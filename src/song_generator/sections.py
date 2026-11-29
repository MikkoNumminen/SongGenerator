"""Where a song is sung and where it is recited, and one take that does both.

Some songs change how their words are delivered: long held lines, then a
passage spoken fast over the beat, then singing again. One bank set up for
either cannot do both. A singing setup draws out the fast words, a reciting
one rattles through the held ones. With --recite-voices a run arranges the song
twice, once with --voices and once with the reciting voices, and each section
keeps the take that suits it.

A section is told from the original's notes. Recitation has many syllables a
second and few of them held. A sung line, however quick, holds some of them.

Both arrangements are plans over the same song, so they are joined before any
audio exists, and the joined plan is rendered and mixed once. A boundary is
moved to the nearest moment when neither arrangement has a word sounding, so no
word is ever cut at one, and the band underneath is never touched.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import config
from .mapping import Plan, sounding_s


@dataclass(frozen=True)
class Section:
    start_s: float
    end_s: float
    recited: bool


def classify(notes: list[dict], duration_s: float) -> list[Section]:
    """The song in sung and recited sections, end to end.

    Each second is judged over a window of config.SECTION_WINDOW_S around it:
    recited when the original starts at least config.RECITE_ONSETS_PER_S
    notes a second there and less than config.RECITE_HELD_FRACTION of the
    singing is in notes held config.RECITE_HELD_NOTE_S or longer. A second
    without notes is sung: silence has no delivery, and a gap inside a
    recited passage closes up when the short runs are folded in.

    A run shorter than config.SECTION_MIN_S joins the run before it. A few
    quick notes inside a sung line are not a change of delivery, and every
    boundary is a place the voice changes.
    """
    end = max(duration_s, max((n["offset_s"] for n in notes), default=0.0))
    seconds = int(end) + (end > int(end))
    half = config.SECTION_WINDOW_S / 2
    kinds = []
    for t in range(seconds):
        inside = [n for n in notes if t - half <= n["onset_s"] < t + half]
        total = sum(n["dur_s"] for n in inside)
        if not inside or total <= 0:
            kinds.append(False)
            continue
        rate = len(inside) / config.SECTION_WINDOW_S
        held = sum(n["dur_s"] for n in inside
                   if n["dur_s"] >= config.RECITE_HELD_NOTE_S) / total
        kinds.append(rate >= config.RECITE_ONSETS_PER_S
                     and held < config.RECITE_HELD_FRACTION)
    runs: list[list] = []
    for t, recited in enumerate(kinds):
        if runs and runs[-1][2] == recited:
            runs[-1][1] = t + 1
        else:
            runs.append([t, t + 1, recited])
    folded: list[list] = []
    for run in runs:
        short = run[1] - run[0] < config.SECTION_MIN_S
        if folded and (short or folded[-1][2] == run[2]):
            folded[-1][1] = run[1]
        else:
            folded.append(list(run))
    # A short first run has nothing before it to join; it takes the next.
    if len(folded) > 1 and folded[0][1] - folded[0][0] < config.SECTION_MIN_S:
        folded[1][0] = folded[0][0]
        folded.pop(0)
    out = [Section(float(s), float(e), bool(r)) for s, e, r in folded]
    if out:
        out[-1] = Section(out[-1].start_s, end, out[-1].recited)
    return out


def _busy(plans: list[Plan]) -> list[tuple[float, float]]:
    """Every stretch any of the plans has a word sounding, merged, with the
    margin either side."""
    margin = config.SECTION_CUT_MARGIN_S
    spans = sorted((p.onset_s - margin, p.onset_s + sounding_s(p) + margin)
                   for plan in plans for p in plan.placements)
    merged: list[list[float]] = []
    for a, b in spans:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def cut_at(boundary_s: float, busy: list[tuple[float, float]]) -> float | None:
    """The moment nearest boundary_s, within config.SECTION_CUT_SEARCH_S,
    when no word sounds: the boundary itself when it falls in a gap, else the
    middle of the nearest gap. None when every moment that close has a word.
    """
    gaps = []
    before = float("-inf")
    for a, b in busy:
        gaps.append((before, a))
        before = b
    gaps.append((before, float("inf")))
    best = None
    for a, b in gaps:
        if a < boundary_s < b:
            return boundary_s
        if b - a <= 0:
            continue
        mid = (a + b) / 2 if a > float("-inf") and b < float("inf") else (
            a if b == float("inf") else b)
        if abs(mid - boundary_s) <= config.SECTION_CUT_SEARCH_S and (
                best is None or abs(mid - boundary_s) < abs(best - boundary_s)):
            best = mid
    return best


def cuts(sections: list[Section], sung: Plan, recited: Plan
         ) -> tuple[list[tuple[float, bool]], list[float]]:
    """Where the take changes plan, and to which.

    Returns ([(time, recited from here on)], [boundaries left out]). A
    boundary with no word-free moment near it is left out, and the section
    before it runs on, rather than cut through a word.
    """
    busy = _busy([sung, recited])
    out: list[tuple[float, bool]] = []
    skipped: list[float] = []
    current = sections[0].recited if sections else False
    for section in sections[1:]:
        if section.recited == current:
            continue
        t = cut_at(section.start_s, busy)
        if t is None or (out and t <= out[-1][0]):
            skipped.append(section.start_s)
            continue
        out.append((t, section.recited))
        current = section.recited
    return out, skipped


def recited_at(t: float, first_recited: bool,
               changes: list[tuple[float, bool]]) -> bool:
    state = first_recited
    for at, recited in changes:
        if t < at:
            break
        state = recited
    return state


def join(sung: Plan, sung_owners: list[int], recited: Plan,
         recited_owners: list[int], first_recited: bool,
         changes: list[tuple[float, bool]], n_sung_voices: int
         ) -> tuple[Plan, list[int]]:
    """One plan: each placement from the arrangement its onset's section
    keeps. The reciting voices are numbered after the singing ones, so the
    owners index the run's whole list of voices."""
    chosen = [(p, o) for p, o in zip(sung.placements, sung_owners)
              if not recited_at(p.onset_s, first_recited, changes)]
    chosen += [(p, o + n_sung_voices)
               for p, o in zip(recited.placements, recited_owners)
               if recited_at(p.onset_s, first_recited, changes)]
    chosen.sort(key=lambda po: po[0].onset_s)
    plan = Plan(placements=[p for p, _ in chosen],
                slots_used=sum(p.n_slots for p, _ in chosen),
                slots_total=sung.slots_total,
                slots_dropped=sung.slots_dropped)
    return plan, [o for _, o in chosen]
