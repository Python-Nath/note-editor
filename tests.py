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

    def test_rejects_bad_formats(self):
        for raw in (b"{}", b'{"version":2,"blocks":[]}', b"{"):
            with self.assertRaises(ValueError):
                read_note(raw)

    def test_colored_text_uses_safe_colors_and_keeps_markdown(self):
        rendered = markdown("[[color=#ef6c00]]**orange** <script>[[/color]]")
        self.assertIn('style="color:#ef6c00"', rendered)
        self.assertIn("<strong>orange</strong>", rendered)
        self.assertNotIn("<script>", rendered)


if __name__ == "__main__":
    unittest.main()
