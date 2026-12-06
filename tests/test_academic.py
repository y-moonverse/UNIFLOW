from datetime import datetime, time

from academic import build_plan, simulation_rows


def test_available_hours_merge_overlaps_and_stop_at_deadline():
    entries = [
        {"start": "2026-12-07T09:30", "end": "2026-12-07T11:00"},
        {"start": "2026-12-07T10:00", "end": "2026-12-07T11:30"},
        {"id": 1, "course": "Algorithms", "title": "Homework",
         "start": "2026-12-07T12:00", "effort": [1, 2, 3], "status": "To do"},
    ]
    rows = simulation_rows(entries, datetime(2026, 12, 7, 9, 15), time(9), time(22), 25)
    assert rows[0]["available_hours"] == 0.75


def test_plan_shares_weekly_capacity_and_excludes_completed_tasks():
    entries = [
        {"id": 1, "start": "2026-12-06T11:00", "effort": [2, 2, 2], "status": "To do"},
        {"id": 2, "start": "2026-12-08T11:00", "effort": [3, 3, 3], "status": "To do"},
        {"id": 3, "start": "2026-12-06T10:00", "effort": [3, 3, 3], "status": "Done"},
    ]
    sessions, unfinished = build_plan(
        entries, datetime(2026, 12, 6, 9), 7, 1, time(9), time(12)
    )
    assert [(start.isoformat(timespec="minutes"), end.hour, task["id"])
            for start, end, task in sessions] == [
        ("2026-12-06T09:00", 10, 1),
        ("2026-12-07T09:00", 10, 2),
    ]
    assert [(task["id"], hours) for task, hours in unfinished] == [(1, 1), (2, 2)]
