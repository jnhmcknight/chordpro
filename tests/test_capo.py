"""Tests for a capo: capo_fret, shapes_key and capo_shapes, and the capo in
each renderer's details."""

import pytest

from chordpro.models import ChordLine
from chordpro.parser import capo_fret, capo_shapes, parse, shapes_key
from chordpro.renderers import render


def chords(song) -> list[str]:
    return [
        segment.chord
        for item in song.body
        for line in getattr(item, "lines", [item])
        if isinstance(line, ChordLine)
        for segment in line.segments
        if segment.chord
    ]


@pytest.mark.parametrize(
    "capo, fret",
    [
        ("2", 2),
        ("Capo 3", 3),
        ("2nd fret", 2),
        (" 11 ", 11),
        (5, 5),
        ("0", 0),
        ("12", 0),
        ("none", 0),
        ("", 0),
        (None, 0),
        (-1, 0),
    ],
)
def test_capo_fret(capo, fret):
    assert capo_fret(capo) == fret


def test_shapes_key_is_the_key_the_capo_lowers_it_to():
    assert shapes_key("A", "2") == "G"
    assert shapes_key("B♭", 3) == "G"
    assert shapes_key("Bm", 2) == "Am"
    assert shapes_key("C", 1) == "B"


def test_no_shapes_key_without_a_key_or_a_capo():
    assert shapes_key(None, 2) is None
    assert shapes_key("A", None) is None
    assert shapes_key("A", "high") is None


def test_capo_shapes_draws_the_chords_as_played_and_keeps_the_key():
    song = capo_shapes(parse("{key: A}\n{capo: 2}\n[A]Grace [E/G#]so [F#m]sweet"))
    assert chords(song) == ["G", "D/F♯", "Em"]
    assert song.meta.key == ["A"]
    assert song.meta.shapes == "G"
    assert song.meta.capo == "2"


def test_capo_shapes_moves_a_section_in_a_key_of_its_own():
    song = parse("{key: A}\n{capo: 2}\n{start_of_chorus}\n[A]Grace\n{end_of_chorus}")
    song.body[0].key = "B"
    shaped = capo_shapes(song)
    assert shaped.body[0].key == "A"
    assert chords(shaped) == ["G"]


@pytest.mark.parametrize("content", ["{capo: 2}\n[A]Grace", "{key: A}\n[A]Grace"])
def test_capo_shapes_leaves_a_song_without_a_key_or_a_capo(content):
    song = parse(content)
    assert capo_shapes(song) is song


@pytest.mark.parametrize("fmt", ["html", "text"])
def test_the_capo_is_shown_with_the_key_of_its_shapes(fmt):
    result = render(parse("{key: A}\n{capo: 2}\n[A]Grace"), format=fmt)
    assert "Capo: 2 (G)" in result


def test_the_html_gives_each_detail_a_span():
    result = render(parse("{key: A}\n{tempo: 72}\n{capo: 2}\n[A]Grace"), format="html")
    assert (
        '<div class="cp-meta"><span class="cp-meta-key">Key: A</span>  |  '
        '<span class="cp-meta-tempo">Tempo: 72</span>  |  '
        '<span class="cp-meta-capo">Capo: 2 (G)</span></div>'
    ) in result


def test_a_capo_that_isnt_a_fret_is_shown_as_written():
    result = render(parse("{key: A}\n{capo: high}\n[A]Grace"), format="text")
    assert "Capo: high" in result


def test_a_capo_without_a_key_is_its_fret():
    result = render(parse("{capo: 2nd fret}\n[A]Grace"), format="text")
    assert "Capo: 2" in result
    assert "Capo: 2 (" not in result


def test_the_shapes_key_is_named_in_the_notation():
    result = render(
        parse("{key: A}\n{capo: 2}\n[A]Grace"), format="text", notation="german"
    )
    assert "Capo: 2 (G)" in result
    result = render(
        parse("{key: C}\n{capo: 1}\n[C]Grace"), format="text", notation="german"
    )
    assert "Capo: 1 (H)" in result


def test_capo_shapes_are_named_for_their_key():
    # Shapes in G (sharps), of a song in A♭ (flats) with a capo on the first fret
    song = capo_shapes(parse("{key: Ab}\n{capo: 1}\n[Ab]Grace [C]so [Db]sweet"))
    result = render(song, format="text", notation="standard")
    assert result.startswith("Key: Ab  |  Capo: 1 (G)\n")
    assert "G      B   C" in result


def test_capo_shapes_in_nashville_numbers_are_the_same_numbers():
    song = capo_shapes(parse("{key: A}\n{capo: 2}\n[A]Grace [E]so"))
    assert "1      5" in render(song, format="text", notation="nashville")


def test_quill_delta_shows_the_capo():
    ops = render(parse("{key: A}\n{capo: 2}\n[A]Grace"), format="quill-delta")
    inserts = [op["insert"] for op in ops["ops"] if isinstance(op.get("insert"), str)]
    assert any("Capo: 2 (G)" in s for s in inserts)
