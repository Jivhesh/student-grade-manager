"""Import scores for existing students from a CSV file."""

import csv
from pathlib import Path


def import_scores(book, source):
    count = 0
    with Path(source).open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        try:
            if next(rows, None) != ["student_id", "subject", "score"]:
                raise ValueError("Expected CSV header: student_id,subject,score")
            for row in rows:
                if not row:
                    continue
                try:
                    student_id, subject, score = row
                    book.set_score(student_id.strip(), subject, float(score))
                except ValueError as error:
                    raise ValueError(f"CSV line {rows.line_num}: {error}") from error
                count += 1
        except csv.Error as error:
            raise ValueError(f"CSV line {rows.line_num}: {error}") from error
    return count
