import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gradebook import Gradebook
from grades import average, letter_grade
from reports import leaderboard, render_report
from storage import load, save


class GradebookTests(unittest.TestCase):
    def setUp(self):
        self.book = Gradebook()
        self.book.add_student("1", "Asha")

    def test_score_boundaries(self):
        for score, expected in [(0, "F"), (60, "D"), (70, "C"), (80, "B"), (90, "A"), (100, "A")]:
            self.assertEqual(letter_grade(score), expected)

    def test_invalid_scores(self):
        for score in (-1, 101, float("nan"), True, "90"):
            with self.assertRaises(ValueError):
                letter_grade(score)

    def test_average(self):
        self.assertIsNone(average([]))
        self.book.set_score("1", "Math", 80)
        self.book.set_score("1", "Python", 100)
        self.assertEqual(self.book.student_average("1"), 90)

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            self.book.add_student("1", "Other")

    def test_student_ids_are_trimmed_for_score_and_average(self):
        self.book.add_student(" 002 ", "Ravi")
        self.book.set_score(" 002 ", "Math", 88)
        self.assertEqual(self.book.student_average(" 002 "), 88)
        self.assertEqual(self.book.students["002"]["scores"], {"Math": 88})

    def test_blank_id_cannot_update_an_existing_score(self):
        self.book.set_score("1", "Math", 75)
        with self.assertRaisesRegex(ValueError, "Unknown student ID"):
            self.book.set_score("  ", "Math", 100)
        with self.assertRaisesRegex(ValueError, "Unknown student ID"):
            self.book.student_average("  ")
        self.assertEqual(self.book.student_average("1"), 75)

    def test_leaderboard(self):
        self.book.add_student("2", "Ravi")
        self.book.set_score("1", "Math", 70)
        self.book.set_score("2", "Math", 95)
        self.assertEqual([row[0] for row in leaderboard(self.book)], ["2", "1"])

    def test_subject_report_rank_and_missing_scores(self):
        self.book.add_student("2", "Ravi")
        self.book.add_student("3", "Nila")
        self.book.set_score("1", "Math", 0)
        self.book.set_score("1", "Python", 100)
        self.book.set_score("2", "Math", 40)
        self.book.set_score("3", "Python", 90)
        self.assertEqual([row[0] for row in leaderboard(self.book)], ["3", "1", "2"])
        self.assertEqual(leaderboard(self.book, "Math"), [
            ("2", "Ravi", 40, "F"), ("1", "Asha", 0, "F")
        ])
        self.assertEqual(render_report(self.book, "History"), "No scores recorded for History.")

    def test_storage_roundtrip(self):
        self.book.set_score("1", "Math", 85)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grades.json"
            save(self.book, path)
            self.assertEqual(load(path).students, self.book.students)

    def test_invalid_gradebook_identifies_file_and_student(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grades.json"
            for record in [
                {"name": "Asha", "scores": []},
                {"name": "Asha", "scores": {"Math": 10**400}},
                {"name": None, "scores": {}},
            ]:
                with self.subTest(record=record):
                    path.write_text(json.dumps({"101": record}), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "grades.json, student '101'"):
                        load(path)

    def test_invalid_root_identifies_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grades.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "grades.json: expected an object"):
                load(path)

    def test_save_replaces_existing_gradebook(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grades.json"
            save(self.book, path)
            self.book.set_score("1", "Math", 98)
            save(self.book, path)
            self.assertEqual(load(path).students, self.book.students)
            self.assertEqual(list(Path(folder).iterdir()), [path])

    def test_save_failure_preserves_existing_gradebook(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "grades.json"
            save(self.book, path)
            original = path.read_bytes()
            self.book.set_score("1", "Math", 98)
            with patch("storage.os.replace", side_effect=OSError("replace failed")):
                with self.assertRaises(OSError):
                    save(self.book, path)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(list(Path(folder).iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
