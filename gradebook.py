"""An in-memory gradebook with validated student records."""

from grades import average, validate_score


class Gradebook:
    def __init__(self):
        self.students = {}

    def add_student(self, student_id, name):
        student_id, name = student_id.strip(), name.strip()
        if not student_id or not name or student_id in self.students:
            raise ValueError("Provide a unique ID and non-empty name")
        self.students[student_id] = {"name": name, "scores": {}}

    def set_score(self, student_id, subject, score):
        student_id = student_id.strip()
        if student_id not in self.students:
            raise ValueError("Unknown student ID")
        subject = subject.strip()
        if not subject:
            raise ValueError("Subject cannot be empty")
        self.students[student_id]["scores"][subject] = validate_score(score)

    def student_average(self, student_id):
        student_id = student_id.strip()
        if student_id not in self.students:
            raise ValueError("Unknown student ID")
        return average(self.students[student_id]["scores"].values())
