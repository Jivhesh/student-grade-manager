"""Save and restore gradebook records as JSON."""

import json
from pathlib import Path
from gradebook import Gradebook


def load(path):
    book = Gradebook()
    path = Path(path)
    if not path.exists():
        return book
    records = json.loads(path.read_text(encoding="utf-8"))
    for student_id, record in records.items():
        book.add_student(student_id, record["name"])
        for subject, score in record["scores"].items():
            book.set_score(student_id, subject, score)
    return book


def save(book, path):
    path = Path(path)
    path.write_text(json.dumps(book.students, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
