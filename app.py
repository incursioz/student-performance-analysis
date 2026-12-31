import csv
import io
import os
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Save data in the same folder as app.py so it always works
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "students.csv")

SUBJECTS = ["math", "science", "english", "computer", "history"]
CSV_HEADERS = ["name", "roll_no", *SUBJECTS, "attendance"]

SAMPLE_STUDENTS = [
    {"name": "Aarav Sharma", "roll_no": "101", "math": 92, "science": 88, "english": 85, "computer": 95, "history": 80, "attendance": 94},
    {"name": "Priya Patel", "roll_no": "102", "math": 78, "science": 82, "english": 90, "computer": 84, "history": 86, "attendance": 91},
    {"name": "Rohan Verma", "roll_no": "103", "math": 45, "science": 52, "english": 60, "computer": 58, "history": 48, "attendance": 72},
    {"name": "Sneha Gupta", "roll_no": "104", "math": 96, "science": 94, "english": 91, "computer": 98, "history": 89, "attendance": 98},
    {"name": "Kabir Singh", "roll_no": "105", "math": 34, "science": 38, "english": 42, "computer": 40, "history": 30, "attendance": 65},
    {"name": "Ananya Nair", "roll_no": "106", "math": 85, "science": 79, "english": 88, "computer": 91, "history": 82, "attendance": 89},
    {"name": "Vikram Rao", "roll_no": "107", "math": 64, "science": 70, "english": 68, "computer": 75, "history": 62, "attendance": 80},
    {"name": "Meera Joshi", "roll_no": "108", "math": 88, "science": 91, "english": 84, "computer": 87, "history": 90, "attendance": 95},
    {"name": "Devansh Kumar", "roll_no": "109", "math": 55, "science": 48, "english": 52, "computer": 60, "history": 44, "attendance": 74},
    {"name": "Ishita Roy", "roll_no": "110", "math": 72, "science": 76, "english": 81, "computer": 79, "history": 74, "attendance": 86},
]


def get_grade(average):
    """Return letter grade based on average percentage."""
    if average >= 90:
        return "A+"
    if average >= 80:
        return "A"
    if average >= 70:
        return "B"
    if average >= 55:
        return "C"
    if average >= 40:
        return "D"
    return "F"


def build_insight(student, average):
    """Generate a simple, human-readable performance tip for each student."""
    scores = {sub: student[sub] for sub in SUBJECTS}
    best_sub = max(scores, key=scores.get).title()
    weak_sub = min(scores, key=scores.get).title()

    if average >= 85 and student["attendance"] >= 85:
        return f"Top performer (Strongest: {best_sub})"
    if student["attendance"] < 75:
        return f"Low attendance; focus on {weak_sub}"
    if scores[weak_sub.lower()] < 40:
        return f"Needs urgent help in {weak_sub}"
    if average >= 60:
        return f"Good in {best_sub}; improve {weak_sub}"
    return f"Needs practice in {weak_sub}"


def load_students():
    """Read all student records from students.csv."""
    if not os.path.exists(DATA_FILE):
        save_students(SAMPLE_STUDENTS)

    students = []
    with open(DATA_FILE, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader):
            try:
                student = {
                    "index": idx,
                    "name": row["name"].strip(),
                    "roll_no": row["roll_no"].strip(),
                    "attendance": int(float(row["attendance"])),
                }
                for sub in SUBJECTS:
                    student[sub] = int(float(row[sub]))

                total = sum(student[sub] for sub in SUBJECTS)
                average = round(total / len(SUBJECTS), 1)
                student["total"] = total
                student["average"] = average
                student["grade"] = get_grade(average)
                student["status"] = "Pass" if average >= 40 else "Needs Attention"
                student["insight"] = build_insight(student, average)
                students.append(student)
            except (KeyError, ValueError):
                continue
    return students


def save_students(students):
    """Write all student records back to students.csv."""
    with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for s in students:
            writer.writerow({field: s[field] for field in CSV_HEADERS})


def analyze_class(students):
    """Compute overall class statistics, subject averages, and grade counts."""
    total_students = len(students)
    grade_counts = {"A+": 0, "A": 0, "B": 0, "C": 0, "D": 0, "F": 0}

    if total_students == 0:
        return {
            "total_students": 0,
            "class_average": 0,
            "pass_rate": 0,
            "top_student": None,
            "subject_averages": {sub.title(): 0 for sub in SUBJECTS},
            "best_subject": "N/A",
            "weakest_subject": "N/A",
            "grade_counts": grade_counts,
            "high_att_avg": 0,
            "low_att_avg": 0,
        }

    class_average = round(sum(s["average"] for s in students) / total_students, 1)
    passed = sum(1 for s in students if s["status"] == "Pass")
    pass_rate = round((passed / total_students) * 100, 1)
    top_student = max(students, key=lambda s: s["average"])

    subject_averages = {}
    for sub in SUBJECTS:
        subject_averages[sub.title()] = round(
            sum(s[sub] for s in students) / total_students, 1
        )

    best_subject = max(subject_averages, key=subject_averages.get)
    weakest_subject = min(subject_averages, key=subject_averages.get)

    for s in students:
        grade_counts[s["grade"]] += 1

    high_att = [s["average"] for s in students if s["attendance"] >= 75]
    low_att = [s["average"] for s in students if s["attendance"] < 75]
    high_att_avg = round(sum(high_att) / len(high_att), 1) if high_att else 0
    low_att_avg = round(sum(low_att) / len(low_att), 1) if low_att else 0

    return {
        "total_students": total_students,
        "class_average": class_average,
        "pass_rate": pass_rate,
        "top_student": top_student,
        "subject_averages": subject_averages,
        "best_subject": best_subject,
        "weakest_subject": weakest_subject,
        "grade_counts": grade_counts,
        "high_att_avg": high_att_avg,
        "low_att_avg": low_att_avg,
    }


@app.route("/")
def index():
    students = load_students()
    stats = analyze_class(students)
    message = request.args.get("msg", "")
    error = request.args.get("err", "")
    return render_template(
        "index.html",
        students=students,
        stats=stats,
        subjects=SUBJECTS,
        message=message,
        error=error,
    )


@app.route("/add", methods=["POST"])
def add_student():
    try:
        name = request.form.get("name", "").strip()
        roll_no = request.form.get("roll_no", "").strip()
        if not name or not roll_no:
            return redirect(url_for("index", err="Please enter both student name and roll number."))

        new_student = {
            "name": name,
            "roll_no": roll_no,
            "attendance": max(0, min(100, int(float(request.form.get("attendance", 0))))),
        }
        for sub in SUBJECTS:
            score = int(float(request.form.get(sub, 0)))
            new_student[sub] = max(0, min(100, score))

        students = load_students()
        students.append(new_student)
        save_students(students)
        return redirect(url_for("index", msg=f"Added {name} successfully!"))
    except ValueError:
        return redirect(url_for("index", err="Please enter valid numbers (0-100) for marks and attendance."))


@app.route("/upload", methods=["POST"])
def upload_csv():
    file = request.files.get("file")
    if not file or file.filename == "":
        return redirect(url_for("index", err="Please choose a CSV file first."))

    try:
        content = file.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(content))
        if reader.fieldnames:
            reader.fieldnames = [col.strip().lower() for col in reader.fieldnames]
        if not reader.fieldnames or not all(col in reader.fieldnames for col in CSV_HEADERS):
            return redirect(
                url_for(
                    "index",
                    err=f"CSV must have columns: {', '.join(CSV_HEADERS)}",
                )
            )

        uploaded = []
        for row in reader:
            student = {
                "name": row["name"].strip(),
                "roll_no": row["roll_no"].strip(),
                "attendance": max(0, min(100, int(float(row["attendance"])))),
            }
            for sub in SUBJECTS:
                student[sub] = max(0, min(100, int(float(row[sub]))))
            uploaded.append(student)

        if not uploaded:
            return redirect(url_for("index", err="The uploaded CSV file has no valid student rows."))

        save_students(uploaded)
        return redirect(url_for("index", msg=f"Loaded {len(uploaded)} students from CSV!"))
    except Exception:
        return redirect(url_for("index", err="Could not read CSV file. Check formatting and numbers."))


@app.route("/delete/<int:row_index>", methods=["POST"])
def delete_student(row_index):
    students = load_students()
    target = next((s for s in students if s["index"] == row_index), None)
    if target is not None:
        remaining = [s for s in students if s["index"] != row_index]
        save_students(remaining)
        return redirect(url_for("index", msg=f"Removed {target['name']}."))
    return redirect(url_for("index", err="Student record not found."))


@app.route("/reset", methods=["POST"])
def reset_data():
    save_students(SAMPLE_STUDENTS)
    return redirect(url_for("index", msg="Sample student data restored!"))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
