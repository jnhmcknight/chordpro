"""
chordpro
~~~~~~~~~~~~~~

A Flask extension that registers Jinja2 template filters for rendering
ChordPro-formatted song content, with multi-notation key support.

Usage::

    from flask import Flask
    from chordpro import ChordPro

    app = Flask(__name__)
    chordpro = ChordPro(app)

Or with the application factory pattern::

    chordpro = ChordPro()

    def create_app():
        app = Flask(__name__)
        chordpro.init_app(app)
        return app

The extension registers two Jinja2 template filters:

* ``chordpro``   — converts a ChordPro string to the requested format,
                   honouring ``flask.g.notation`` (``"standard"``,
                   ``"german"``, ``"latin"``).  The optional *format*
                   argument selects the output format (default ``"html"``);
                   built-in values are ``"html"``, ``"text"``, and
                   ``"quill-delta"``.  Pass a ``BaseRenderer`` instance for
                   a fully custom output type.

                   Examples::

                       {{ song.content | chordpro }}
                       {{ song.content | chordpro("text") }}
                       {{ song.content | chordpro("quill-delta") }}

* ``format_key`` — formats a key integer (0–23) as a human-readable key
                   name in the active notation.

Custom output formats
---------------------
Subclass ``BaseRenderer``, implement ``render()``, and register::

    from chordpro import BaseRenderer, register_renderer

    class PdfRenderer(BaseRenderer):
        def render(self, song, semi_to_name=None):
            ...  # return PDF bytes

    register_renderer("pdf", PdfRenderer)

Then use ``{{ song.content | chordpro("pdf") }}`` in templates, or call
``render(song, semi_to_name, format="pdf")`` directly in Python.
"""

from .constants import KEY_NAMES, FLAT, SHARP, DOUBLE_FLAT, DOUBLE_SHARP, NATURAL
from .models import (
    # Content line types
    Segment,
    ChordLine,
    LyricLine,
    BreakLine,
    CommentLine,
    CommentItalic,
    CommentBox,
    Highlight,
    # Chord / transposition items
    ChordDefinition,
    ChordDiagram,
    Transpose,
    # Layout / flow-control items
    ChorusRef,
    Image,
    NewPage,
    NewPhysicalPage,
    ColumnBreak,
    Columns,
    GridOn,
    GridOff,
    NewSong,
    # Section types
    Verse,
    Chorus,
    Bridge,
    PreChorus,
    Outro,
    Intro,
    Tab,
    Grid,
    Tag,
    Interlude,
    Solo,
    Instrumental,
    Abc,
    Lilypond,
    Svg,
    TextBlock,
    Section,
    # Song
    SongMeta,
    Song,
)
from .parser import (
    apply_transpose_directives,
    build_chord_semi_to_name,
    build_key_semi_to_name,
    build_nashville_semi_to_name,
    build_transposed_semi_to_name,
    capo_fret,
    capo_shapes,
    format_key,
    key_to_semitone,
    nashville_parts,
    nashville_text,
    parse,
    shapes_key,
    shift_key,
    song_parts,
    transpose_parts,
    transpose_song,
)
from .renderers import (
    BaseRenderer,
    HtmlRenderer,
    TextRenderer,
    QuillDeltaRenderer,
    PdfRenderer,
    render,
    render_many,
    register_renderer,
    render_html,
    chordpro_to_html,
)

__all__ = [
    # Extension
    "ChordPro",
    # Parser
    "parse",
    "build_chord_semi_to_name",
    "build_nashville_semi_to_name",
    "build_transposed_semi_to_name",
    "build_key_semi_to_name",
    "format_key",
    "key_to_semitone",
    "nashville_parts",
    "nashville_text",
    "capo_fret",
    "capo_shapes",
    "shapes_key",
    "shift_key",
    "apply_transpose_directives",
    "song_parts",
    "transpose_parts",
    "transpose_song",
    # Renderer
    "BaseRenderer",
    "HtmlRenderer",
    "TextRenderer",
    "QuillDeltaRenderer",
    "PdfRenderer",
    "render",
    "render_many",
    "register_renderer",
    "render_html",
    "chordpro_to_html",
    # Content line types
    "Segment",
    "ChordLine",
    "LyricLine",
    "BreakLine",
    "CommentLine",
    "CommentItalic",
    "CommentBox",
    "Highlight",
    # Chord / transposition
    "ChordDefinition",
    "ChordDiagram",
    "Transpose",
    # Layout / flow-control
    "ChorusRef",
    "Image",
    "NewPage",
    "NewPhysicalPage",
    "ColumnBreak",
    "Columns",
    "GridOn",
    "GridOff",
    "NewSong",
    # Section types
    "Verse",
    "Chorus",
    "Bridge",
    "PreChorus",
    "Outro",
    "Intro",
    "Tab",
    "Grid",
    "Tag",
    "Interlude",
    "Solo",
    "Instrumental",
    "Abc",
    "Lilypond",
    "Svg",
    "TextBlock",
    "Section",
    # Song
    "SongMeta",
    "Song",
    # Constants
    "KEY_NAMES",
    "FLAT",
    "SHARP",
    "DOUBLE_FLAT",
    "DOUBLE_SHARP",
    "NATURAL",
]


def __getattr__(name):
    # The Flask extension needs Flask, which only the "flask" extra installs:
    # it is imported when asked for, so the rest works without it
    if name == "ChordPro":
        from .extensions.flask import ChordPro

        return ChordPro
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
