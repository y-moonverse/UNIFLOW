"""Local academic records and deadline-aware study scheduling."""
import json
import os
import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import datetime, time, timedelta
from pathlib import Path

KINDS = ("Assignment", "Class", "Exam", "Lecture video", "Personal event")
DB_PATH = Path(os.environ.get(
    "UNIFLOW_DB", Path(__file__).with_name("uniflow.sqlite3")
))


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS entries (id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "record TEXT NOT NULL)"
    )
    return connection


def load_entries():
    with closing(connect()) as connection:
        return [
            dict(json.loads(record), id=entry_id)
            for entry_id, record in connection.execute("SELECT id, record FROM entries")
        ]


def save_entry(entry, entry_id=None):
    payload = json.dumps(entry, ensure_ascii=False)
    with closing(connect()) as connection, connection:
        if entry_id is None:
            connection.execute("INSERT INTO entries (record) VALUES (?)", (payload,))
        else:
            result = connection.execute(
                "UPDATE entries SET record = ? WHERE id = ?", (payload, entry_id)
            )
            if result.rowcount == 0:
                raise ValueError("This entry was deleted. Refresh the page to continue.")


def delete_entry(entry_id):
    with closing(connect()) as connection, connection:
        connection.execute("DELETE FROM entries WHERE id = ?", (entry_id,))


def study_tasks(entries):
    return sorted(
        (entry for entry in entries if "effort" in entry and entry["status"] != "Done"),
        key=lambda entry: (entry["start"], entry["id"]),
    )


def free_windows(entries, now, deadline, daily_start=time(9), daily_end=time(22)):
    """Yield free intervals within daily study hours, merging overlapping events."""
    busy = sorted(
        (datetime.fromisoformat(entry["start"]), datetime.fromisoformat(entry["end"]))
        for entry in entries if entry.get("end")
    )
    day = now.date()
    while day <= deadline.date():
        cursor = max(now, datetime.combine(day, daily_start))
        limit = min(deadline, datetime.combine(day, daily_end))
        for start, end in busy:
            if start >= limit:
                break
            if end <= cursor:
                continue
            if cursor < start:
                yield cursor, start
            cursor = max(cursor, end)
        if cursor < limit:
            yield cursor, limit
        day += timedelta(days=1)


def week_start(day):
    return day - timedelta(days=day.weekday())


def available_hours(entries, now, deadline, daily_start, daily_end, weekly_hours):
    seconds_per_week = defaultdict(float)
    for start, end in free_windows(entries, now, deadline, daily_start, daily_end):
        seconds_per_week[week_start(start.date())] += (end - start).total_seconds()
    return sum(min(seconds / 3600, weekly_hours) for seconds in seconds_per_week.values())


def simulation_rows(entries, now, daily_start, daily_end, weekly_hours):
    return [
        {
            "course": entry["course"],
            "task_name": entry["title"],
            "due_date": entry["start"],
            **dict(zip(("optimistic", "likely", "pessimistic"), entry["effort"])),
            "available_hours": available_hours(
                entries, now, datetime.fromisoformat(entry["start"]),
                daily_start, daily_end, weekly_hours
            ),
        }
        for entry in study_tasks(entries)
    ]


def build_plan(entries, now, days, weekly_hours, daily_start, daily_end):
    """Allocate likely effort earliest-deadline-first without booking a slot twice."""
    horizon = datetime.combine(now.date() + timedelta(days=days), time.min)
    windows = iter(free_windows(entries, now, horizon, daily_start, daily_end))
    window = next(windows, None)
    weekly_remaining = {}
    sessions, unfinished = [], []
    for entry in study_tasks(entries):
        deadline = datetime.fromisoformat(entry["start"])
        remaining = timedelta(hours=entry["effort"][1])
        while remaining and window and window[0] < deadline:
            start, end = window
            week = week_start(start.date())
            budget = weekly_remaining.setdefault(week, timedelta(hours=weekly_hours))
            if not budget:
                window = next(windows, None)
                continue
            finish = min(end, deadline, start + remaining, start + budget)
            duration = finish - start
            sessions.append((start, finish, entry))
            remaining -= duration
            weekly_remaining[week] -= duration
            window = (finish, end) if finish < end else next(windows, None)
        if remaining:
            unfinished.append((entry, remaining.total_seconds() / 3600))
    return sessions, unfinished
