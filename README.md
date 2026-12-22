# Student Grade Manager

A dependency-free Python CLI for managing student grades, calculating averages, and ranking students. Requires Python 3.8 or later.

## Quick start

```sh
python3 main.py add 101 "Example Student"
python3 main.py score 101 Math 85
python3 main.py score 101 Python 95
python3 main.py report
python3 main.py report --subject Math
python3 main.py report --student 101
```

Scores must be between 0 and 100. The report uses an unweighted average and a simple A–F grading scale (not an official university CGPA calculation). Students without scores are excluded from rankings.

Use `report --subject Math` to rank students by their Math score only. Subject names are case-sensitive, and students without a score in the selected subject are omitted.

Use `report --student 101` to see one student's scores, letter grades, and average. The student and subject filters are separate report modes.

Use `--file example.json` before the command to select a different local data file. Do not commit real student records.

## Import scores from CSV

Create a UTF-8 CSV with the header `student_id,subject,score`. Add students before importing their scores. For example:

```csv
student_id,subject,score
101,Math,85
101,Python,95
```

Run `python3 main.py import-scores scores.csv`. Later rows replace earlier scores for the same student and subject. A failed import leaves the saved gradebook untouched.

## Tests

```sh
python3 -m unittest -v
```
