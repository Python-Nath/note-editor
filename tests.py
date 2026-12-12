import base64
import json
import unittest

from note_editor import highlight_input, read_note, render_document
from note_editor.render import markdown


class NoteEditorTests(unittest.TestCase):
    def test_round_trip_and_render(self):
        raw = json.dumps({"version": 1, "blocks": [{"type": "code", "text": "print('safe')", "language": "python"}]}).encode()
        canonical = read_note(raw)
        self.assertIn(b'"version":1', canonical)
        self.assertIn("print", render_document(canonical))
        self.assertIn('<span class="nb">print', highlight_input("print('safe')", "python"))

    def test_blank_note_can_be_saved_and_reopened(self):
        raw = json.dumps({"version": 1, "blocks": [{"type": "text", "text": ""}]}).encode()
        reopened = json.loads(read_note(raw))
        self.assertEqual(reopened["blocks"], [{"type": "text", "text": "", "width": "full"}])

    def test_rejects_bad_formats(self):
        for raw in (b"{}", b'{"version":2,"blocks":[]}', b"{"):
            with self.assertRaises(ValueError):
                read_note(raw)

    def test_colored_text_uses_safe_colors_and_keeps_markdown(self):
        rendered = markdown("[[color=#ef6c00]]**orange** <script>[[/color]]")
        self.assertIn('style="color:#ef6c00"', rendered)
        self.assertIn("<strong>orange</strong>", rendered)
        self.assertNotIn("<script>", rendered)

    def test_nested_font_sizes_render_without_markup_leaking(self):
        source = "[[size=32px]]dsddsd[[size=14px]]sd[[/size]][[/size]]"
        rendered = markdown(source)
        self.assertIn('<span style="font-size:32px">dsddsd<span style="font-size:14px">sd</span></span>', rendered)
        self.assertNotIn("[[size=", rendered)

    def test_mixed_nested_styles_are_balanced_and_safe(self):
        source = "[[color=#d32f2f]][[size=24px]]<script>bad</script>[[/size]][[/color]]"
        rendered = markdown(source)
        self.assertIn('style="color:#d32f2f"', rendered)
        self.assertIn('style="font-size:24px"', rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertNotIn("<script>", rendered)
        self.assertNotIn("[[", rendered)

    def test_broken_and_deep_format_markers_do_not_leak(self):
        for source in (
            "[[size=32px]]unfinished text",
            "[[size=32px]][[color=#123456]]crossed[[/size]][[/color]]",
            "[[size=32px]]" * 12 + "deep" + "[[/size]]" * 12,
        ):
            self.assertNotIn("[[", markdown(source))

    def test_saved_note_reopens_with_nested_sizes_and_colors(self):
        source = "[[size=32px]][[color=#1565c0]]Large[[size=14px]]small[[/size]][[/color]][[/size]]"
        document = {"version": 1, "blocks": [{"type": "text", "text": source}]}
        saved = read_note(json.dumps(document).encode())
        self.assertEqual(json.loads(saved)["blocks"][0]["text"], source)
        rendered = render_document(saved)
        self.assertIn('font-size:32px', rendered)
        self.assertIn('font-size:14px', rendered)
        self.assertIn('color:#1565c0', rendered)
        self.assertNotIn("[[size=", rendered)

    def test_table_insertion_control_is_not_shown(self):
        from pathlib import Path
        editor = Path(__file__).parent / "note_editor" / "assets" / "editor.js"
        self.assertNotIn('tr("Insert table")', editor.read_text())
        self.assertNotIn("<table>", markdown("| A | B |\n| --- | --- |\n| 1 | 2 |"))

    def test_editor_csp_allows_sanitized_formatting_but_not_inline_scripts(self):
        from pathlib import Path
        html = (Path(__file__).parent / "note_editor" / "assets" / "desktop.html").read_text()
        policy = next(line for line in html.splitlines() if "Content-Security-Policy" in line)
        self.assertIn("style-src-attr 'unsafe-inline'", policy)
        self.assertIn("script-src 'self' qrc:", policy)
        self.assertNotIn("script-src 'unsafe-inline'", policy)

    def test_pdf_print_rules_preserve_styles_and_hide_keyboard_focus(self):
        from pathlib import Path
        css = (Path(__file__).parent / "note_editor" / "assets" / "desktop.css").read_text()
        self.assertIn("@page { size: portrait", css)
        self.assertIn("#note-preview:focus { outline: none; }", css)
        self.assertIn("-webkit-print-color-adjust: exact", css)


if __name__ == "__main__":
    unittest.main()
