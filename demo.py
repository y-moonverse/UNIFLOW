"""Start UniFlow with a fresh set of fictional records for a demonstration."""
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory


def seed_demo(save_entry, today):
    tomorrow = today + timedelta(days=1)
    later = today + timedelta(days=3)
    records = [
        dict(kind="Assignment", course="Open Source Software", title="Team project report",
             start=f"{tomorrow}T12:00", effort=[18, 20, 24], status="In progress"),
        dict(kind="Class", course="Open Source Software", title="Project workshop",
             start=f"{tomorrow}T09:00", end=f"{tomorrow}T10:30", location="Room 302"),
        dict(kind="Exam", course="Mobile Programming", title="Practical exam",
             start=f"{later}T14:00", end=f"{later}T15:30", location="Computer Lab A",
             effort=[2, 3, 5], status="To do"),
        dict(kind="Lecture video", course="Algorithms", title="Dynamic programming",
             start=f"{later}T18:00", effort=[0.75] * 3, minutes=45, status="To do"),
        dict(kind="Personal event", course="", title="Club meeting",
             start=f"{tomorrow}T10:00", end=f"{tomorrow}T11:00", location="Student Center"),
    ]
    for record in records:
        save_entry(record)


def main():
    with TemporaryDirectory(prefix="uniflow-demo-") as directory:
        demo_db = str(Path(directory) / "demo.sqlite3")
        os.environ["UNIFLOW_DB"] = demo_db
        from academic import save_entry

        seed_demo(save_entry, date.today())
        app = Path(__file__).with_name("app.py")
        return subprocess.call([sys.executable, "-m", "streamlit", "run", str(app), *sys.argv[1:]])


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        pass
