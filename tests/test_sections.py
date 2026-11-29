"""Sung and recited sections, and the one take joined from both.

What it promises, and each test below holds one of these:

- fast, unheld notes are recited and held ones are sung, however quick;
- a few quick notes inside a sung line do not change the delivery;
- the sections cover the whole song, end to end;
- the take changes arrangement only where no word of either sounds, so no
  word is cut at a boundary, and a boundary with no such moment is left out;
- each placement comes from the arrangement its section keeps, and the
  reciting voices are numbered after the singing ones;
- the command line refuses what a sectioned take cannot be combined with.
"""

import pytest
from factories import make_unit

from song_generator import cli, config
from song_generator import sections as parts
from song_generator.cli import build_parser
from song_generator.mapping import Placement, Plan


def notes(start, end, per_s, dur):
    """Notes from start to end, per_s a second, each dur long."""
    out, t = [], start
    while t < end - 1e-9:
        out.append({"onset_s": t, "offset_s": t + dur, "dur_s": dur})
        t += 1.0 / per_s
    return out


def sung(start, end):
    return notes(start, end, 2.5, 0.38)


def recited(start, end):
    return notes(start, end, 5.0, 0.15)


class TestClassify:
    def test_fast_unheld_notes_are_recited_and_held_ones_sung(self):
        song = sung(0, 20) + recited(20, 40) + sung(40, 60)
        got = parts.classify(song, 60.0)
        assert [s.recited for s in got] == [False, True, False]
        assert abs(got[1].start_s - 20) <= 2 and abs(got[1].end_s - 40) <= 2

    def test_a_quick_line_that_holds_its_notes_is_sung(self):
        song = notes(0, 30, 5.0, 0.35)
        assert [s.recited for s in parts.classify(song, 30.0)] == [False]

    def test_a_few_quick_notes_in_a_sung_line_do_not_change_delivery(self):
        song = sung(0, 20) + recited(20, 21) + sung(21, 40)
        assert [s.recited for s in parts.classify(song, 40.0)] == [False]

    def test_the_sections_cover_the_whole_song(self):
        song = sung(2, 20) + recited(20, 40) + sung(40, 55)
        got = parts.classify(song, 61.5)
        assert got[0].start_s == 0.0 and got[-1].end_s == 61.5
        assert all(a.end_s == b.start_s for a, b in zip(got, got[1:]))

    def test_no_notes_is_one_sung_section(self):
        assert parts.classify([], 10.0) == [parts.Section(0.0, 10.0, False)]


def place(onset, length, unit):
    return Placement(unit=unit, onset_s=onset, slot_span_s=length,
                     play_s=length, n_slots=1, phrase=0, do_shift=False,
                     target_s=length)


@pytest.fixture
def word():
    return make_unit(["delta"], name="delta_1.wav")


def length(word):
    """How long one test word sounds, measured rather than assumed."""
    return parts.sounding_s(place(0.0, 0.5, word))


def plan_every(word, start, end, step):
    out, t = [], start
    while t < end:
        out.append(place(t, 0.5, word))
        t += step
    return Plan(placements=out)


class TestCuts:
    def test_a_cut_falls_where_neither_arrangement_sounds(self, word):
        s = length(word)
        period = 2 * s + 1.0
        a = plan_every(word, 0.0, 30.0, period)
        b = plan_every(word, s + 0.2, 30.0, period)
        # the boundary lands inside one of a's words
        boundary = 3 * period + s / 2
        secs = [parts.Section(0, boundary, False),
                parts.Section(boundary, 30, True)]
        changes, skipped = parts.cuts(secs, a, b)
        assert not skipped and len(changes) == 1
        t, to = changes[0]
        assert to is True and t != boundary
        for p in a.placements + b.placements:
            end = p.onset_s + parts.sounding_s(p)
            assert not (p.onset_s - config.SECTION_CUT_MARGIN_S < t
                        < end + config.SECTION_CUT_MARGIN_S)

    def test_a_boundary_with_no_quiet_moment_is_left_out(self, word):
        s = length(word)
        solid = plan_every(word, 0.0, 30.0, s / 2)
        secs = [parts.Section(0, 15, False), parts.Section(15, 30, True)]
        changes, skipped = parts.cuts(secs, solid, solid)
        assert changes == [] and skipped == [15]

    def test_no_word_is_cut_and_each_comes_from_its_section(self, word):
        s = length(word)
        period = 2 * s + 1.0
        a = plan_every(word, 0.0, 30.0, period)
        b = plan_every(word, s + 0.2, 30.0, period)
        secs = [parts.Section(0, 10, False), parts.Section(10, 20, True),
                parts.Section(20, 30, False)]
        changes, _ = parts.cuts(secs, a, b)
        assert [to for _, to in changes] == [True, False]
        plan, owners = parts.join(a, [k % 2 for k in range(len(a.placements))],
                                  b, [k % 2 for k in range(len(b.placements))],
                                  False, changes, n_sung_voices=2)
        assert any(o >= 2 for o in owners) and any(o < 2 for o in owners)
        for p, o in zip(plan.placements, owners):
            assert (o >= 2) == parts.recited_at(p.onset_s, False, changes)
            later = [t for t, _ in changes if t > p.onset_s]
            if later:
                assert p.onset_s + parts.sounding_s(p) < later[0]
        assert [p.onset_s for p in plan.placements] == sorted(
            p.onset_s for p in plan.placements)
        assert plan.slots_used == len(plan.placements)


def parse(*argv):
    return build_parser().parse_args(["song.mp4", *argv])


class TestCommandLine:
    def test_the_flag_takes_banks_from_the_table(self):
        names = sorted(config.BANKS)
        assert parse("--recite-voices", *names[:2]).recite_voices == names[:2]

    def test_a_sectioned_take_files_apart_from_the_sung_one(self):
        a, b = sorted(config.BANKS)[:2]
        args = parse("--bank", a, "--recite-voices", b)
        assert cli.output_bank_name(args) == f"{a}.recite-{b}"

    @pytest.mark.parametrize("extra, says", [
        (["--arrangement", "x.arr"], "replays one"),
        (["--words-dir", "x"], "--words-dir"),
    ])
    def test_what_it_cannot_be_combined_with_is_refused(self, extra, says,
                                                         capsys):
        b = sorted(config.BANKS)[1]
        args = parse("--recite-voices", b, *extra)
        with pytest.raises(SystemExit):
            cli.refuse_contradicting_recite(build_parser(), args)
        assert says in capsys.readouterr().err

    def test_one_bank_cannot_both_sing_and_recite(self, capsys):
        a = sorted(config.BANKS)[0]
        args = parse("--bank", a, "--recite-voices", a)
        with pytest.raises(SystemExit):
            cli.refuse_contradicting_recite(build_parser(), args)
        assert "both sing and recite" in capsys.readouterr().err
