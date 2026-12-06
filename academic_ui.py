"""Streamlit screens for manual records, schedule and study plan."""
from datetime import datetime, time, timedelta

import streamlit as st

from academic import KINDS, build_plan, delete_entry, save_entry

STATUSES = ("To do", "In progress", "Done")
VIDEO_STATUSES = ("Not watched", "Watching", "Watched")


def show_entries(entries, now):
    st.subheader("My entries")
    if notice := st.session_state.pop("entry_notice", None):
        st.success(notice)
    kind = st.radio("Entry type", KINDS, horizontal=True)
    by_id = {entry["id"]: entry for entry in entries if entry["kind"] == kind}
    selected = st.selectbox(
        "Add or edit", [None, *by_id], key=f"entry_picker_{kind}",
        format_func=lambda key: "＋ Add new" if key is None else
        f"{by_id[key]['title']} · {by_id[key]['start'].replace('T', ' ')} (#{key})",
    )
    entry = by_id.get(selected, {})
    scheduled = kind in ("Class", "Exam", "Personal event")
    study = kind in ("Assignment", "Exam", "Lecture video")
    start_at = datetime.fromisoformat(entry["start"]) if entry else datetime.combine(
        now.date(), time(9) if scheduled else time(23, 59)
    )
    end_at = datetime.fromisoformat(entry["end"]) if entry.get("end") else (
        start_at + timedelta(hours=1)
    )
    revision = st.session_state.get("entry_revision", 0)
    with st.form(f"entry_{kind}_{selected}_{revision}"):
        title = st.text_input("Title", value=entry.get("title", ""))
        course = "" if kind == "Personal event" else st.text_input(
            "Course", value=entry.get("course", "")
        )
        left, right = st.columns(2)
        day = left.date_input("Date" if scheduled else "Deadline date", value=start_at.date())
        clock = right.time_input(
            "Start time" if scheduled else "Deadline time", value=start_at.time(), step=60
        )

        end = None
        location = ""
        if scheduled:
            left, right = st.columns(2)
            end_day = left.date_input(
                "End date", value=end_at.date() if end_at.date() != start_at.date() else None,
                help="Leave blank when the event ends on the start date."
            )
            end_clock = right.time_input("End time", value=end_at.time(), step=60)
            end = datetime.combine(end_day or day, end_clock)
            location = st.text_input("Location", value=entry.get("location", ""))

        effort = None
        minutes = None
        status = ""
        if study:
            options = VIDEO_STATUSES if kind == "Lecture video" else STATUSES
            current = STATUSES.index(entry.get("status", "To do"))
            status = STATUSES[options.index(st.selectbox("Status", options, index=current))]
            if kind == "Lecture video":
                minutes = st.number_input(
                    "Video duration (minutes)", min_value=1, value=entry.get("minutes", 30)
                )
                effort = [minutes / 60] * 3
            else:
                columns = st.columns(3)
                effort = [
                    column.number_input(label, min_value=0.0, value=float(value), step=0.25)
                    for column, label, value in zip(
                        columns, ("Optimistic (h)", "Likely (h)", "Pessimistic (h)"),
                        entry.get("effort", [1.0, 2.0, 3.0])
                    )
                ]
        submit = st.form_submit_button("Save changes" if entry else "Add entry")

    if submit:
        start = datetime.combine(day, clock)
        if not title.strip() or (kind != "Personal event" and not course.strip()):
            st.error("Enter a title and a course for academic entries.")
        elif end and end <= start:
            st.error("End time must be after the start time.")
        elif effort and effort != sorted(effort):
            st.error("Enter estimated hours in ascending order.")
        else:
            updated = {
                "kind": kind, "title": title.strip(), "course": course.strip(),
                "start": start.isoformat(timespec="minutes"),
            }
            if end:
                updated.update(end=end.isoformat(timespec="minutes"), location=location.strip())
            if effort:
                updated.update(effort=effort, status=status)
            if minutes is not None:
                updated["minutes"] = minutes
            try:
                save_entry(updated, selected)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.session_state.entry_notice = "Entry updated." if entry else "Entry added."
                st.session_state.entry_revision = revision + 1
                st.rerun()

    if entry:
        confirmed = st.checkbox("Confirm deletion", key=f"delete_{selected}_{revision}")
        if st.button("Delete entry", disabled=not confirmed):
            delete_entry(selected)
            st.session_state.entry_notice = "Entry deleted."
            st.rerun()

    if by_id:
        st.dataframe([
            {
                "Title": item["title"], "Course": item["course"],
                "Start / deadline": item["start"].replace("T", " "),
                "End": item.get("end", "").replace("T", " "),
                "Location": item.get("location", ""),
                "Duration (min)": item.get("minutes"),
                "Status": (VIDEO_STATUSES[STATUSES.index(item["status"])]
                           if kind == "Lecture video" else item.get("status", "")),
            }
            for item in sorted(by_id.values(), key=lambda item: item["start"])
        ], hide_index=True)


def show_schedule(entries, now):
    st.subheader("My Schedule")
    first_day = st.date_input("From", value=now.date())
    days = st.selectbox("Show next", [7, 14, 30], format_func=lambda value: f"{value} days")
    start = datetime.combine(first_day, time.min)
    end = start + timedelta(days=days)
    rows = [
        {
            "Start / deadline": entry["start"].replace("T", " "),
            "End": entry.get("end", "").replace("T", " "),
            "Type": entry["kind"], "Title": entry["title"],
            "Course": entry["course"], "Location": entry.get("location", ""),
        }
        for entry in sorted(entries, key=lambda item: item["start"])
        if datetime.fromisoformat(entry["start"]) < end
        and (
            datetime.fromisoformat(entry["end"]) > start if entry.get("end")
            else datetime.fromisoformat(entry["start"]) >= start
        )
    ]
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.info("No entries in this date range.")


def show_plan(entries, now, capacity, daily_start, daily_end):
    st.subheader("Study Plan")
    days = st.selectbox("Plan through the next", [7, 14, 30],
                        format_func=lambda value: f"{value} days")
    st.caption("Earlier deadlines come first. Sessions use likely effort, fit around "
               "scheduled events, and share your weekly study limit.")
    sessions, unfinished = build_plan(entries, now, days, capacity, daily_start, daily_end)
    if sessions:
        st.dataframe([
            {
                "Start": start.strftime("%Y-%m-%d %H:%M"),
                "End": end.strftime("%Y-%m-%d %H:%M"),
                "Course": entry["course"], "Task": entry["title"],
                "Type": entry["kind"],
            }
            for start, end, entry in sessions
        ], hide_index=True)
    else:
        st.info("No study sessions fit the current plan.")
    if unfinished:
        st.markdown("**Effort still to schedule**")
        st.dataframe([
            {"Course": entry["course"], "Task": entry["title"],
             "Deadline": entry["start"].replace("T", " "), "Hours": round(hours, 2)}
            for entry, hours in unfinished
        ], hide_index=True)
