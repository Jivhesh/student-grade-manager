"""Core grade calculations for the student grade manager."""

import math


def validate_score(score):
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Score must be a number")
    if not math.isfinite(score) or not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")
    return score


def letter_grade(score):
    validate_score(score)
    for threshold, letter in ((90, "A"), (80, "B"), (70, "C"), (60, "D")):
        if score >= threshold:
            return letter
    return "F"


def average(scores):
    values = [validate_score(score) for score in scores]
    return sum(values) / len(values) if values else None
