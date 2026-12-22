"""Generate summaries for a gradebook."""

from grades import letter_grade


def leaderboard(book, subject=None):
    rows = []
    for student_id, record in book.students.items():
        score = (book.student_average(student_id) if subject is None
                 else record["scores"].get(subject))
        if score is not None:
            rows.append((student_id, record["name"], score, letter_grade(score)))
    return sorted(rows, key=lambda row: (-row[2], row[0]))


def render_report(book, subject=None):
    rows = leaderboard(book, subject)
    if not rows:
        if subject is not None:
            return f"No scores recorded for {subject}."
        return "No graded students yet."
    return "\n".join(f"{sid}: {name} — {score:.2f}% ({grade})" for sid, name, score, grade in rows)


def render_student_report(book, student_id):
    overall = book.student_average(student_id)
    record = book.students[student_id]
    lines = [f"{student_id}: {record['name']}"]
    if overall is None:
        return "\n".join(lines + ["No scores recorded."])

    for subject, score in sorted(record["scores"].items()):
        lines.append(f"{subject}: {score:.2f}% ({letter_grade(score)})")
    lines.append(f"Average: {overall:.2f}% ({letter_grade(overall)})")
    return "\n".join(lines)
