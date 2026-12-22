import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from gradebook import Gradebook
from storage import save


class StudentReportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "grades.json"
        book = Gradebook()
        book.add_student("101", "Asha")
        book.add_student("102", "Ravi")
        book.set_score("101", "Python", 100)
        book.set_score("101", "Math", 0)
        save(book, path)
        main = Path(__file__).with_name("main.py")
        self.command = [sys.executable, str(main), "--file", str(path), "report"]

    def run_report(self, *options):
        return subprocess.run(self.command + list(options), capture_output=True, text=True)

    def test_student_scores_and_average(self):
        result = self.run_report("--student", "101")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            ["101: Asha", "Math: 0.00% (F)", "Python: 100.00% (A)", "Average: 50.00% (F)"],
        )

    def test_student_without_scores(self):
        result = self.run_report("--student", "102")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines(), ["102: Ravi", "No scores recorded."])

    def test_unknown_student(self):
        result = self.run_report("--student", "999")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Unknown student ID", result.stderr)

    def test_conflicting_filters(self):
        result = self.run_report("--student", "101", "--subject", "Math")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not allowed with argument", result.stderr)

    def test_padded_student_id_uses_the_saved_id_in_the_heading(self):
        result = self.run_report("--student", " 101 ")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[0], "101: Asha")
