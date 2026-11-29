"""The fitted strategy: whole words, each chosen for the melody it lands on.

What it promises, and each test below holds one of these:

- no word sounds shorter than it was recorded, and none overlaps the next;
- every word starts on one of the melody's notes;
- the word chosen is the one whose own recorded contour follows the notes,
  not merely the one that starts on the right pitch;
- it does not sing the same word every time a figure comes round;
- a saved take replays to the same plan, through the bank's own declaration.
"""

import json
import random

import pytest
from factories import make_unit

from song_generator import arrange, banks
from song_generator.mapping import Slot, plan_fitted


def _slots(n=48, dur=0.4, rising=False):
    out, at = [], 0.0
    for i in range(n):
        midi = 53.0 + 2.0 * (i % 4) if rising else 53.0 + (i % 5)
        out.append(Slot(at, at + dur, midi, phrase=i // 8))
        at += dur
        if i % 8 == 7:
            at += 0.6
    return out


def _bank(n=8):
    units = []
    for i in range(n):
        words = ["delta"] if i % 2 else ["bravo", "tango"]
        units.append(make_unit(words, name=f"clip_{i}.wav"))
    return units


def _declare(path, strategy="fitted", never_split=True):
    (path / "bank.json").write_text(json.dumps({
        "levels": {"conservative": {"strategy": strategy},
                   "wild": {"strategy": strategy}},
        "never_split": never_split,
    }), encoding="utf-8")


class TestWholeWords:
    def test_no_word_is_shorter_than_its_recording(self):
        plan = plan_fitted(_slots(), _bank(), random.Random(1), split=False)
        assert plan.placements
        for p in plan.placements:
            assert p.target_s >= p.unit.duration_s - 1e-9
            assert p.play_s == p.target_s

    def test_a_slow_pace_never_asks_more_than_the_engine_stretches(self):
        """A bank read at 0.8 starts 1.25x long. Drawing that out by the
        whole FIT_LENGTH_RANGE asked for more than TIME_STRETCH_RANGE, and a
        word the renderer cannot make that long is not where the cursor
        thinks it ends."""
        from song_generator import config
        plan = plan_fitted(_slots(dur=1.5), _bank(), random.Random(1),
                           reading_speed=0.8, split=False)
        hi = config.TIME_STRETCH_RANGE[1]
        for p in plan.placements:
            assert p.target_s <= p.unit.duration_s * hi + 1e-9

    def test_nothing_overlaps(self):
        plan = plan_fitted(_slots(dur=0.15), _bank(), random.Random(1),
                           split=False)
        for a, b in zip(plan.placements, plan.placements[1:]):
            assert b.onset_s >= a.onset_s + a.target_s - 1e-9

    def test_every_word_starts_on_a_note(self):
        slots = _slots()
        onsets = {round(s.onset_s, 6) for s in slots}
        plan = plan_fitted(slots, _bank(), random.Random(1), split=False)
        for p in plan.placements:
            assert round(p.onset_s, 6) in onsets
            assert p.slots and p.slots[0].onset_s == p.onset_s


class TestChoosing:
    def test_the_word_whose_contour_follows_the_notes_wins(self):
        """Both start on the right note after one shift. Only one rises where
        the singer rises, and a whole clip keeps its own contour."""
        flat = make_unit(["bravo", "tango"], name="flat.wav")
        rising = make_unit(["bravo", "tango"], name="rising.wav")
        rising.syllable_midi = [53.0, 55.0, 57.0, 59.0][:rising.syllables]
        rising.midi = rising.syllable_midi[0]
        flat.midi = 53.0
        plan = plan_fitted(_slots(8, rising=True), [flat, rising],
                           random.Random(3), play={"tie_band": 0.0},
                           split=False)
        assert plan.placements[0].unit.name == "rising.wav"

    def test_it_does_not_sing_one_word_over_and_over(self):
        units = [make_unit(["delta"], name=f"d{i}.wav") for i in range(6)]
        plan = plan_fitted(_slots(), units, random.Random(5),
                           play={"tie_band": 0.0}, split=False)
        names = [p.unit.name for p in plan.placements]
        assert all(a != b for a, b in zip(names, names[1:]))
        assert len(set(names)) == len(units)


class TestDeclared:
    def test_fitted_is_a_strategy_a_bank_may_declare(self, tmp_path):
        _declare(tmp_path)
        assert banks.strategy_for(tmp_path, "wild") == "fitted"

    def test_build_uses_it_and_the_levels_differ(self, tmp_path):
        _declare(tmp_path)
        units = _bank(10)
        takes = []
        for level in ("conservative", "wild"):
            plan = arrange.build(_slots(), units, level, 7, song="f", bank="f",
                                 bank_dir=tmp_path)[0]
            assert all(not p.split for p in plan.placements)
            takes.append([p.unit.name for p in plan.placements])
        assert takes[0] != takes[1]

    def test_a_fitted_take_replays_to_the_same_plan(self, tmp_path):
        _declare(tmp_path)
        units = _bank(10)
        plan, arrangement, _ = arrange.build(
            _slots(), units, "wild", 7, song="f", bank="f", bank_dir=tmp_path)
        replayed = arrange.realise(
            arrange.parse_text(arrange.render_text(arrangement),
                               bank_words={w for u in units for w in u.words}),
            _slots(), units, bank_dir=tmp_path)

        def fingerprint(p):
            return [(x.unit.name, round(x.onset_s, 3), x.n_slots,
                     round(x.target_s, 3)) for x in p.placements]
        assert fingerprint(replayed) == fingerprint(plan)

    @pytest.mark.parametrize("level", ["conservative", "wild"])
    def test_the_seed_brings_the_take_back(self, tmp_path, level):
        _declare(tmp_path)
        units = _bank(10)
        twice = [[p.unit.name for p in arrange.build(
            _slots(), units, level, 9, song="f", bank="f",
            bank_dir=tmp_path)[0].placements] for _ in range(2)]
        assert twice[0] == twice[1]
