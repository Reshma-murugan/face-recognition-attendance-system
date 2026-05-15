# Face Recognition Attendance System

A Django-based attendance system with real-time face recognition and liveness detection (blink-based anti-spoofing).

## Features

- **Real-time face recognition** using dlib + OpenCV
- **Liveness detection** via Eye Aspect Ratio (EAR) blink detection — prevents photo/video spoofing
- **Web admin panel** for managing students, courses, degrees, departments, and attendance records
- **Configurable time window** — attendance only within a daily deadline
- **Duplicate prevention** — one attendance mark per student per day

## Tech Stack

- **Backend:** Django 5 + SQLite
- **Face Recognition:** dlib + OpenCV
- **Liveness:** EAR (Eye Aspect Ratio) blink detection
- **Frontend:** Django templates (HTML/CSS)

## Setup

### Requirements
- Python 3.10 (dlib requires Python 3.10 on Windows)
- Windows (for the prebuilt dlib wheel)

### Installation

1. **Install dlib** (Windows Python 3.10):
   Obtain a compatible `dlib‑19.22.99‑cp310‑cp310‑win_amd64.whl` and install:
   ```
   pip install dlib-19.22.99-cp310-cp310-win_amd64.whl
   ```

2. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

3. **Run migrations:**
   ```
   python manage.py migrate
   ```

4. **Start the web server:**
   ```
   python manage.py runserver
   ```
   Open http://127.0.0.1:8000

### Usage

1. **Login:** `admin` / `admin` (hardcoded — change in production)
2. **Add Degree → Add Department → Add Admission** (student with photo)
3. **Set Time** — define the attendance deadline for today
4. **Run face recognition:**
   ```
   python Attendance.py
   ```
   Press `q` in the camera window to quit.

5. **View attendance** at `/attendanceList/`

## Project Structure

```
Attendance/
├── Attendance.py          # Face recognition camera script
├── manage.py              # Django entry point
├── appdata/               # Django app (models, views, forms)
│   ├── models.py          # Admission, Degree, Department, Attendance, SetTime
│   └── views.py           # CRUD views for all models
├── templates/             # HTML templates (16 files)
├── static/                # CSS, JS, fonts, icons
├── media/upload/          # Student photos (excluded from git)
└── db.sqlite3             # SQLite database (excluded from git)
```
