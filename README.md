# Student Performance Analysis

A beginner-friendly web application built with **Python (Flask)**, **HTML**, **CSS**, and **Chart.js** to analyze student marks, attendance, and overall class performance.

## Features
- **Summary Cards**: Total students, class average, pass rate (>= 40%), and top performer.
- **Automatic Insights**: Identifies the strongest subject, subject needing focus, and attendance impact.
- **Interactive Charts**: Subject-wise average bar chart and grade distribution doughnut chart.
- **Add Student & Delete Records**: Add new students directly through the web form (students.csv updates automatically).
- **CSV Upload**: Upload a class .csv file (
ame, roll_no, math, science, english, computer, history, attendance) for instant analysis.
- **Search & Filter**: Search by student name or roll number and filter by Pass / Needs Attention.

## Project Structure
- `app.py` — Flask backend, CSV handling, grade & insight calculations
- `templates/index.html` — Dashboard UI & Chart.js visualizations
- `static/style.css` — Styling and responsive layout
- `students.csv` — Sample dataset of 10 students
- `requirements.txt` — Python dependencies

## How to Run Locally
```bash
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000` in your browser.