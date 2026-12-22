"""Command-line interface for the grade manager."""

import argparse
from reports import render_report, render_student_report
from score_csv import import_scores
from storage import load, save


def main():
    parser = argparse.ArgumentParser(description="Manage student grades")
    parser.add_argument("--file", default="gradebook.json")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("id")
    add.add_argument("name")
    score = commands.add_parser("score")
    score.add_argument("id")
    score.add_argument("subject")
    score.add_argument("value", type=float)
    score_import = commands.add_parser("import-scores", help="Import scores from a CSV file")
    score_import.add_argument("csv_path")
    report = commands.add_parser("report")
    report_filter = report.add_mutually_exclusive_group()
    report_filter.add_argument("--subject", help="Rank students by this subject's score")
    report_filter.add_argument("--student", metavar="ID", help="Show one student's subject grades")
    args = parser.parse_args()
    try:
        book = load(args.file)
        if args.command == "add":
            book.add_student(args.id, args.name)
            save(book, args.file)
        elif args.command == "score":
            book.set_score(args.id, args.subject, args.value)
            save(book, args.file)
        elif args.command == "import-scores":
            count = import_scores(book, args.csv_path)
            if count:
                save(book, args.file)
            print(f"Imported {count} score rows.")
        elif args.student is not None:
            print(render_student_report(book, args.student.strip()))
        else:
            subject = args.subject.strip() if args.subject is not None else None
            if subject == "":
                raise ValueError("Subject cannot be empty")
            print(render_report(book, subject))
    except (ValueError, OSError, KeyError, AttributeError, TypeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
