"""Generate summaries for a gradebook."""

from grades import letter_grade


def leaderboard(book):
    rows = []
    for student_id, record in book.students.items():
        score = book.student_average(student_id)
        if score is not None:
            rows.append((student_id, record["name"], score, letter_grade(score)))
    return sorted(rows, key=lambda row: (-row[2], row[0]))


def render_report(book):
    rows = leaderboard(book)
    if not rows:
        return "No graded students yet."
    return "\n".join(f"{sid}: {name} — {score:.2f}% ({grade})" for sid, name, score, grade in rows)
