# UniFlow 🚀

UniFlow is an open-source study planner. Students can add assignments, classes, exams, lecture videos, and personal events in one place. The app estimates which tasks may need more time than the student has before the deadline. It also suggests when to study around classes and personal plans. No school account is needed.

## Live demo

**[Open UniFlow on Render](https://uniflow-xdzz.onrender.com)**

We deployed UniFlow on Render so you can try the project directly in your browser. You can explore the app without downloading the source files, installing Python, or starting a local server. The first visit may take a moment if the service has been idle.

![UniFlow dashboard with task deadlines and risk scores](docs/demo/dashboard.png)

## Optional local setup

Open the project folder in a terminal. Use Python 3.14. On macOS or Linux, run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python demo.py
```

Open [http://localhost:8501](http://localhost:8501). The demo adds fictional records with dates based on the day it starts. Press **Control+C** to stop it. Each launch starts a fresh demo.

For personal use, run `python -m streamlit run app.py` in the same environment. This saves entries in the local `uniflow.sqlite3` file.

## Deploy on Render

1. Extract the source ZIP. Push its contents to a **public GitHub repository**. The repository root should contain `README.md`, `LICENSE`, `app.py`, `render.yaml`, and `.python-version`. Keep the `docs/` folder so the screenshots appear on GitHub.
2. In Render, select **New → Blueprint** and connect the GitHub repository. Render reads `render.yaml` and creates a Python web service.
3. After the deploy finishes, open the service URL and check that the demo dashboard loads.

If setting up a **Web Service** manually, use these settings:

| Setting | Value |
| --- | --- |
| Runtime | Python |
| Build command | `python -m pip install -r requirements.txt` |
| Start command | `python demo.py --server.address 0.0.0.0 --server.port "$PORT" --server.headless true` |
| Health check path | `/_stcore/health` |
| Time zone environment variable | `TZ=Asia/Seoul` |

The public demo shares temporary example data with its visitors. Use fictional entries there. On the free plan, the first visit after a period of inactivity can take longer, and the demo resets when the service restarts. [Render Blueprints](https://render.com/docs/infrastructure-as-code) · [Render free plan](https://render.com/docs/free)

## Two-minute walkthrough

1. **Dashboard.** Find **Team project report** in **Results**. Open **Distribution** to compare the simulated work hours with the time available before the deadline.
2. **My entries.** Add an assignment named **Data Structures Practice** with a deadline of tomorrow. Select an existing entry to edit it or confirm its deletion. Select **Dynamic programming** under **Lecture video**, change its status to **Watched**, and save it. The video leaves the active task list.
3. **My Schedule.** View classes, exams, deadlines, and personal events together. Choose a 7-, 14-, or 30-day range.
4. **Study Plan.** View the suggested study sessions and the work that still needs a time slot. Change the daily study window or weekly limit to see how the plan changes.

![Assignment form with a deadline and three time estimates](docs/demo/my-entries.png)

![Study Plan showing suggested sessions and unscheduled work](docs/demo/study-plan.png)

## How it works

- **Available hours.** For each task, UniFlow counts time between now and the deadline inside the daily study window. It removes scheduled class, exam, and personal event time and applies the weekly study limit.
- **Simulation.** For assignments and exam preparation, the optimistic, likely, and pessimistic estimates define a triangular distribution. UniFlow draws 1,000 sample durations by default. A lecture video uses its entered length as a fixed duration.
- **Overrun risk.** This is the share of simulated durations that exceed the available hours. Low is below 20%, Medium is 20% to below 50%, and High is 50% or more. For example, a task that needs 18–24 hours has a 100% overrun risk if only one hour is available.
- **P90 and weekly workload.** P90 is the 90th percentile of the simulated durations. The weekly chart adds the P90 values of tasks due in each week and compares the total with the weekly study limit.
- **Study sessions.** The planner uses the likely estimate and schedules earlier deadlines first. It assigns each time slot once. The start of an exam is the deadline for preparing for it. Classes and personal events are entered one date at a time.

![Simulated work hours and the available-hours marker](docs/demo/distribution.png)

## Source code and credits

| File | Role |
| --- | --- |
| `app.py` | Streamlit dashboard, charts, and navigation |
| `simulation.py` | Original UniFlow simulation, risk scores, and weekly workload |
| `academic.py` | Local record storage, free-time calculation, and study planning |
| `academic_ui.py` | Forms, schedule view, and study plan view |
| `demo.py` | Fictional demo data and app launcher |
| `tests/` | Tests for the simulation and scheduling logic |

This release builds on the existing MIT-licensed UniFlow codebase. We added manual entry, local storage, study scheduling, and a hosted demo. The original copyright notice is in [LICENSE](LICENSE). Streamlit supplies the web interface, NumPy supplies random sampling, pandas supplies data tables, Altair supplies charts, SQLite supplies local storage, and pytest runs the tests.

## Video references
- **Studyo**, [studyo.co](https://studyo.co/en/students): source of the general idea (turning
  deadlines into a realistic plan). No code or assets were used.
- **NumPy documentation**, [`numpy.random.Generator.triangular`](https://numpy.org/doc/stable/reference/random/generated/numpy.random.Generator.triangular.html)
- [Streamlit](https://streamlit.io), [pandas](https://pandas.pydata.org), [Altair](https://altair-viz.github.io) and [pytest](https://pytest.org) (open-source libraries used as dependencies)
- **Three-point estimation (PERT-style) and Monte Carlo simulation** are standard
  project-management and statistics techniques.
- **Choi, S., *Programming Meets Mathematics: Probability* and *Python: Standard Library*
  (lecture slides), Dept. of Computer Science and Engineering, SEOULTECH**,
  https://github.com/mint-lab/prog_meets_math: background on random variables,
  probability distributions (CDF), random sampling and the central limit theorem.
- **Streamlit Crash Course: From Zero to Data App** explains how to build an interactive Python web app. [Streamlit on YouTube](https://www.youtube.com/watch?v=d7fnzDQ5qM8)
- **What is a Monte Carlo Simulation?** explains how repeated simulations can help estimate project risk. [Online PM Courses on YouTube](https://www.youtube.com/watch?v=PMISi2ZyuR8)

## Tests and license

After installing the dependencies, run `python -m pytest -q`.

UniFlow is released under the [MIT License](LICENSE).
