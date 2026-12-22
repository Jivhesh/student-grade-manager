import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gradebook import Gradebook
from storage import load, save


class ScoreImportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.gradebook = Path(directory.name) / "grades.json"
        self.source = Path(directory.name) / "scores.csv"
        book = Gradebook()
        book.add_student("101", "Asha")
        book.set_score("101", "Math", 85)
        save(book, self.gradebook)

    def run_import(self, content):
        self.source.write_text(content, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(Path(__file__).with_name("main.py")),
             "--file", str(self.gradebook), "import-scores", str(self.source)],
            capture_output=True, text=True,
        )

    def test_import_updates_existing_scores_and_handles_quoted_subjects(self):
        result = self.run_import(
            '\ufeffstudent_id,subject,score\n101,Math,0\n101,"Art, History",98\n'
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            load(self.gradebook).students["101"]["scores"], {"Math": 0, "Art, History": 98}
        )

    def test_invalid_later_row_preserves_the_saved_gradebook(self):
        original = self.gradebook.read_bytes()
        result = self.run_import("student_id,subject,score\n101,Math,90\n999,Math,80\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("CSV line 3: Unknown student ID", result.stderr)
        self.assertEqual(self.gradebook.read_bytes(), original)

    def test_unterminated_quoted_field_does_not_save_earlier_rows(self):
        original = self.gradebook.read_bytes()
        result = self.run_import('student_id,subject,score\n101,Math,90\n101,"Art,88\n')
        self.assertEqual(result.returncode, 1)
        self.assertIn("CSV line 3:", result.stderr)
        self.assertEqual(self.gradebook.read_bytes(), original)
