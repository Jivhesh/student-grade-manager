"""Save and restore gradebook records as JSON."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from gradebook import Gradebook


def load(path):
    book = Gradebook()
    path = Path(path)
    if not path.exists():
        return book
    try:
        records = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise ValueError(f"Invalid gradebook {path}: {error}") from error
    if not isinstance(records, dict):
        raise ValueError(f"Invalid gradebook {path}: expected an object of student records")
    for student_id, record in records.items():
        try:
            if not isinstance(record, dict) or not isinstance(record.get("name"), str):
                raise ValueError("expected a record with a student name")
            scores = record.get("scores")
            if not isinstance(scores, dict):
                raise ValueError("expected a scores object")
            book.add_student(student_id, record["name"])
            for subject, score in scores.items():
                book.set_score(student_id.strip(), subject, score)
        except ValueError as error:
            raise ValueError(f"Invalid gradebook {path}, student {student_id!r}: {error}") from error
    return book


def save(book, path):
    """Replace the gradebook only after the complete new file is written."""
    path = Path(path)
    data = json.dumps(book.students, indent=2, ensure_ascii=False) + "\n"
    temporary_path = None
    try:
        # Writing beside the destination keeps the replacement on one filesystem.
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                prefix=f".{path.name}.", delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(data)
            temporary.flush()
            os.fsync(temporary.fileno())
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
