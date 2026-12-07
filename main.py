"""Command-line interface for the grade manager."""

import argparse
from reports import render_report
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
    commands.add_parser("report")
    args = parser.parse_args()
    try:
        book = load(args.file)
        if args.command == "add":
            book.add_student(args.id, args.name)
            save(book, args.file)
        elif args.command == "score":
            book.set_score(args.id, args.subject, args.value)
            save(book, args.file)
        else:
            print(render_report(book))
    except (ValueError, OSError, KeyError, AttributeError, TypeError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
