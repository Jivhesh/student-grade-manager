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
    records = json.loads(path.read_text(encoding="utf-8"))
    for student_id, record in records.items():
        book.add_student(student_id, record["name"])
        for subject, score in record["scores"].items():
            book.set_score(student_id, subject, score)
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
