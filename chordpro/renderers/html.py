from __future__ import annotations

import html as _html

try:
    from markupsafe import Markup
except ImportError:  # pragma: no cover
    Markup = str  # type: ignore[misc,assignment]

from ..models import (
    BreakLine,
    ChordDiagram,
    ChordLine,
    ChorusRef,
    ColumnBreak,
    Columns,
    CommentBox,
    CommentItalic,
    CommentLine,
    GridOff,
    GridOn,
    Highlight,
    Image,
    LyricLine,
    NewPage,
    NewPhysicalPage,
    NewSong,
    Song,
    Transpose,
)
from ..parser import _convert_chord_root, nashville_parts
from .base import BaseRenderer


class HtmlRenderer(BaseRenderer):
    """Renders a ``Song`` to ``markupsafe.Markup`` HTML."""

    def render(self, song: Song, semi_to_name: dict | None = None) -> Markup:
        return Markup("\n".join(self._render_song(song, semi_to_name)))

    def _render_song(self, song: Song, semi_to_name: dict | None = None) -> list[str]:
        parts = []
        header = self._render_header(song.meta)
        if header:
            parts.append(header)
        semi_to_name = self._song_names(song, semi_to_name)
        for item in song.body:
            if hasattr(item, "lines"):
                parts.append(
                    self._render_section(item, self._section_names(item, semi_to_name))
                )
            else:
                rendered = self._render_line(item, semi_to_name)
                if rendered:
                    parts.append(rendered)
        footer = self._render_footer(song.meta)
        if footer:
            parts.append(footer)
        return parts

    def render_many(
        self, songs: list[Song], semi_to_name: dict | None = None
    ) -> Markup:
        """Render multiple *songs* into a single HTML string.

        Each song is wrapped in ``<div class="cp-song">`` so they can be styled
        or targeted independently.
        """
        song_parts = []
        for song in songs:
            song_parts.append(
                '<div class="cp-song">\n'
                + "\n".join(self._render_song(song, semi_to_name))
                + "\n</div>"
            )
        return Markup("\n".join(song_parts))

    def _render_header(self, meta) -> str:
        inner = []
        if meta.title:
            inner.append(f'<div class="cp-title">{_html.escape(meta.title)}</div>')
        for sub in meta.subtitle:
            inner.append(f'<div class="cp-subtitle">{_html.escape(sub)}</div>')
        if meta.artist:
            inner.append(
                f'<div class="cp-artist">{_html.escape(", ".join(meta.artist))}</div>'
            )
        if meta.album:
            inner.append(
                f'<div class="cp-album">{_html.escape(", ".join(meta.album))}</div>'
            )
        if meta.composer:
            inner.append(
                f'<div class="cp-composer">{_html.escape(", ".join(meta.composer))}</div>'
            )
        # Each detail in a span of its own (cp-meta-key, …), for a page to
        # restyle or rewrite (the key and capo, when it transposes the chart)
        info_parts = []
        if meta.key:
            info_parts.append(("key", "Key: " + ", ".join(meta.key)))
        if meta.time:
            info_parts.append(("time", "Time: " + ", ".join(meta.time)))
        if meta.tempo:
            info_parts.append(("tempo", "Tempo: " + ", ".join(meta.tempo)))
        capo = self._capo_label(meta)
        if capo:
            info_parts.append(("capo", capo))
        if info_parts:
            spans = "  |  ".join(
                f'<span class="cp-meta-{kind}">{_html.escape(text)}</span>'
                for kind, text in info_parts
            )
            inner.append(f'<div class="cp-meta">{spans}</div>')
        if not inner:
            return ""
        return '<div class="cp-header">\n' + "\n".join(inner) + "\n</div>"

    def _render_footer(self, meta) -> str:
        if not meta.copyright:
            return ""
        inner = [
            f'<div class="cp-copyright">{_html.escape(c)}</div>' for c in meta.copyright
        ]
        return '<div class="cp-footer">\n' + "\n".join(inner) + "\n</div>"

    def _chord_display(self, chord: str, semi_to_name: dict | None) -> tuple[str, str]:
        display = self._finalize_chord(
            _convert_chord_root(chord, semi_to_name) if semi_to_name else chord
        )
        parts = nashville_parts(display)
        if parts is not None:
            # Nashville numbers: the quality raised, so that "1" and "7sus4"
            # don't run together
            base, raised, bass = (_html.escape(part) for part in parts)
            chord_html = f'{base}<sup class="cp-chord-quality">{raised}</sup>{bass}'
        else:
            chord_html = _html.escape(display) if display else "&nbsp;"
        data_attr = f' data-chord="{_html.escape(chord)}"' if chord else ""
        return chord_html, data_attr

    def _render_chord_line(
        self, chord_line: ChordLine, semi_to_name: dict | None
    ) -> str:
        buf = ['<div class="cp-line">']
        for index, seg in enumerate(chord_line.segments):
            if seg.chord is not None:
                chord_html, data_attr = self._chord_display(seg.chord, semi_to_name)
                lyric_html = _html.escape(seg.lyric) if seg.lyric else "&nbsp;"
                if chord_line.splits_word(index):
                    # Within a word: the page's stylesheet fills .cp-hyphen
                    # with hyphens wherever the chord, wider than its
                    # syllable, leaves a gap before the rest of the word
                    lyric_html = (
                        f'<span class="cp-lyric-row"><span class="cp-lyric">{lyric_html}</span>'
                        f'<span class="cp-hyphen" aria-hidden="true"></span></span>'
                    )
                    unit_class = "cp-unit cp-split"
                else:
                    lyric_html = f'<span class="cp-lyric">{lyric_html}</span>'
                    unit_class = "cp-unit"
                buf.append(
                    f'<span class="{unit_class}">'
                    f'<span class="cp-chord"{data_attr}>{chord_html}</span>'
                    f"{lyric_html}"
                    f"</span>"
                )
            elif seg.lyric:
                buf.append(
                    f'<span class="cp-lyric-only">{_html.escape(seg.lyric)}</span>'
                )
        buf.append("</div>")
        return "".join(buf)

    def _render_line(self, line, semi_to_name: dict | None) -> str:  # noqa: PLR0911
        if isinstance(line, ChordLine):
            return self._render_chord_line(line, semi_to_name)
        if isinstance(line, LyricLine):
            return f'<div class="cp-lyric-line">{_html.escape(line.text)}</div>'
        if isinstance(line, BreakLine):
            return '<div class="cp-break"></div>'
        if isinstance(line, CommentLine):
            return f'<div class="cp-comment">{_html.escape(line.text)}</div>'
        if isinstance(line, CommentItalic):
            return f'<div class="cp-comment cp-comment-italic">{_html.escape(line.text)}</div>'
        if isinstance(line, CommentBox):
            return f'<div class="cp-comment cp-comment-box">{_html.escape(line.text)}</div>'
        if isinstance(line, Highlight):
            return f'<div class="cp-highlight">{_html.escape(line.text)}</div>'
        if isinstance(line, ChorusRef):
            label_html = _html.escape(line.label) if line.label else ""
            inner = (
                f'<span class="cp-chorus-ref-label">{label_html}</span>'
                if label_html
                else ""
            )
            return f'<div class="cp-chorus-ref">{inner}</div>'
        if isinstance(line, Image):
            return f'<div class="cp-image" data-raw="{_html.escape(line.raw)}"></div>'
        if isinstance(line, ChordDiagram):
            return f'<div class="cp-chord-diagram" data-chord="{_html.escape(line.name)}"></div>'
        if isinstance(line, Transpose):
            value = str(line.semitones) if line.semitones is not None else ""
            return f'<span class="cp-transpose" data-semitones="{_html.escape(value)}" hidden></span>'
        if isinstance(line, NewPage):
            return '<div class="cp-new-page"></div>'
        if isinstance(line, NewPhysicalPage):
            return '<div class="cp-new-physical-page"></div>'
        if isinstance(line, ColumnBreak):
            return '<div class="cp-column-break"></div>'
        if isinstance(line, Columns):
            return f'<div class="cp-columns" data-count="{line.count}"></div>'
        if isinstance(line, GridOn):
            return '<span class="cp-grid-on" hidden></span>'
        if isinstance(line, GridOff):
            return '<span class="cp-grid-off" hidden></span>'
        if isinstance(line, NewSong):
            return '<hr class="cp-new-song">'
        # ChordDefinition has no visual rendering
        return ""

    def _render_section(self, section, semi_to_name: dict | None) -> str:
        # A section in a key of its own says which, for the page (data-key,
        # the key's standard name) and to read (after its label)
        key = getattr(section, "key", None)
        key_attr = f' data-key="{_html.escape(key)}"' if key else ""
        label_html = _html.escape(section.label)
        if key:
            key_html = (
                f'<span class="cp-section-key">'
                f"{_html.escape(self._section_key(section) or key)}</span>"
            )
            label_html = f"{label_html} – {key_html}" if label_html else key_html
        parts = [
            f'<div class="cp-section" data-section="{_html.escape(section.kind)}"'
            f"{key_attr}>",
            f'<div class="cp-section-label">{label_html}</div>',
        ]
        for line in section.lines:
            parts.append(self._render_line(line, semi_to_name))
        parts.append("</div>")
        return "\n".join(parts)
