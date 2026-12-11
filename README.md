# Study Session Logger

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Stdlib Only](https://img.shields.io/badge/Dependencies-None%20%28stdlib%20only%29-orange.svg)](https://docs.python.org/3/library/)

A simple terminal app that logs study sessions per subject, stores them in JSON, and shows where your study time actually goes — per-subject totals, percentage share, your least-studied subject, and a weekly summary.

## Features

- **Live timer** — `start` / `stop` a study timer for any subject.
- **Manual logging** — log minutes directly, e.g. `log Physics 45`.
- **JSON storage** — sessions are saved in a local `sessions.json` file; no database, no setup.
- **Per-subject totals** — total minutes per subject, sorted best to worst.
- **Percentage share** — see what share of your study time each subject gets.
- **Least-studied subject** — instantly spot the subject you're neglecting.
- **Weekly summary** — a recap of the last 7 days.
- **Demo mode** — `--demo` prints a sample report without touching any files or waiting for input.
- **Stdlib only** — no third-party packages to install.

## How to Run

Requires Python 3.8 or newer. No installation needed.

```bash
# See a sample report (no input needed)
python3 study_session_logger.py --demo

# Start a live timer for a subject
python3 study_session_logger.py start Maths

# Stop the timer and log the session
python3 study_session_logger.py stop

# Log minutes manually
python3 study_session_logger.py log Physics 45

# See per-subject totals, % share and least-studied subject
python3 study_session_logger.py summary

# See the last 7 days
python3 study_session_logger.py week

# List every logged session
python3 study_session_logger.py list
```

## Example Output

```
$ python3 study_session_logger.py --demo
Study Session Logger — demo (sample data, nothing saved)

Study Summary
========================================
Total sessions: 7
Total time:     510 min (8.5 hours)
----------------------------------------
Maths           270 min   52.9%  ##########
Physics         165 min   32.4%  ######
Chemistry        45 min    8.8%  #
English          30 min    5.9%  #
----------------------------------------
Least-studied subject: English (30 min) — give it some love!

Weekly total: 510 min (8.5 hours) across 4 subjects.
Top subject: Maths — 270 min (52.9% of your study time).

Tip: run 'python3 study_session_logger.py log Maths 30' to log a real session.
```

## How It Works

- Sessions are stored as a list of `{subject, minutes, date}` objects in `sessions.json` next to the script.
- A live timer saves its start time to `.active_session.json`; `stop` converts the elapsed time into a logged session (minimum 1 minute).
- Reports are computed fresh from the JSON file every time, so you can edit or delete entries by hand if needed.

## Author

**Shabd Vyas** — Junior AI Engineer | [GitHub](https://github.com/shabdvyas) | [Portfolio](https://shabdvyas.in)
