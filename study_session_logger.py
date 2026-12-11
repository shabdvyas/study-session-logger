#!/usr/bin/env python3
"""
Study Session Logger — log study sessions per subject from the terminal.

Features
--------
* Start / stop a live study timer, or log minutes manually.
* Sessions are stored in a local JSON file (sessions.json by default).
* Per-subject totals, percentage share, least-studied subject,
  and a weekly summary — all from the standard library.

Usage
-----
    python3 study_session_logger.py start Maths
    python3 study_session_logger.py stop
    python3 study_session_logger.py log Physics 45
    python3 study_session_logger.py summary
    python3 study_session_logger.py week
    python3 study_session_logger.py list
    python3 study_session_logger.py --demo
"""

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta

DEFAULT_DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sessions.json")
ACTIVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".active_session.json")


# ---------------------------------------------------------------------------
# Storage
# ---------------------------------------------------------------------------
def load_sessions(path=DEFAULT_DATA_FILE):
    """Load the list of saved sessions from JSON (empty list if none)."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_sessions(sessions, path=DEFAULT_DATA_FILE):
    """Save the list of sessions to JSON."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(sessions, f, indent=2)


def add_session(subject, minutes, when=None, path=DEFAULT_DATA_FILE):
    """Record one session and return it."""
    sessions = load_sessions(path)
    entry = {
        "subject": subject.strip(),
        "minutes": int(minutes),
        "date": (when or datetime.now()).strftime("%Y-%m-%d %H:%M"),
    }
    sessions.append(entry)
    save_sessions(sessions, path)
    return entry


# ---------------------------------------------------------------------------
# Active timer (start / stop)
# ---------------------------------------------------------------------------
def start_timer(subject):
    """Begin a live timer for a subject (saved to a small state file)."""
    if os.path.exists(ACTIVE_FILE):
        with open(ACTIVE_FILE, "r", encoding="utf-8") as f:
            active = json.load(f)
        print(f"Already studying {active['subject']} since {active['started']}.")
        print("Run 'stop' first, or 'log <subject> <minutes>' for a manual entry.")
        return False
    active = {"subject": subject.strip(), "started": datetime.now().strftime("%Y-%m-%d %H:%M"),
              "epoch": time.time()}
    with open(ACTIVE_FILE, "w", encoding="utf-8") as f:
        json.dump(active, f, indent=2)
    print(f"Timer started for {active['subject']} at {active['started']}.")
    print("Run 'stop' when you finish to log the session.")
    return True


def stop_timer(path=DEFAULT_DATA_FILE):
    """Stop the live timer and log the elapsed minutes."""
    if not os.path.exists(ACTIVE_FILE):
        print("No active timer. Run 'start <subject>' first.")
        return None
    with open(ACTIVE_FILE, "r", encoding="utf-8") as f:
        active = json.load(f)
    os.remove(ACTIVE_FILE)
    minutes = max(1, round((time.time() - active["epoch"]) / 60))
    entry = add_session(active["subject"], minutes, path=path)
    print(f"Stopped. Logged {minutes} min of {active['subject']} "
          f"(started {active['started']}).")
    return entry


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------
def totals_by_subject(sessions):
    """Return {subject: total_minutes} for a list of sessions."""
    totals = defaultdict(int)
    for s in sessions:
        totals[s["subject"]] += int(s["minutes"])
    return dict(totals)


def report_summary(sessions):
    """Print per-subject totals, % share and the least-studied subject."""
    if not sessions:
        print("No sessions logged yet. Try 'log Maths 30' or '--demo'.")
        return
    totals = totals_by_subject(sessions)
    grand = sum(totals.values())
    print("Study Summary")
    print("=" * 40)
    print(f"Total sessions: {len(sessions)}")
    print(f"Total time:     {grand} min ({grand / 60:.1f} hours)")
    print("-" * 40)
    for subject, mins in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        share = (mins / grand * 100) if grand else 0
        bar = "#" * max(1, int(share / 5))
        print(f"{subject:<15} {mins:>4} min  {share:5.1f}%  {bar}")
    print("-" * 40)
    least = min(totals.items(), key=lambda kv: kv[1])
    print(f"Least-studied subject: {least[0]} ({least[1]} min) — give it some love!")


def report_week(sessions, now=None):
    """Print a summary of the last 7 days."""
    now = now or datetime.now()
    cutoff = now - timedelta(days=7)
    recent = []
    for s in sessions:
        try:
            when = datetime.strptime(s["date"], "%Y-%m-%d %H:%M")
        except (KeyError, ValueError):
            continue
        if when >= cutoff:
            recent.append(s)
    print(f"Weekly Summary ({cutoff.strftime('%d %b')} – {now.strftime('%d %b %Y')})")
    print("=" * 40)
    if not recent:
        print("No sessions in the last 7 days.")
        return
    report_summary(recent)


def list_sessions(sessions):
    """Print every logged session, newest last."""
    if not sessions:
        print("No sessions logged yet.")
        return
    print(f"{'Date':<17} {'Subject':<15} Minutes")
    print("-" * 40)
    for s in sessions:
        print(f"{s['date']:<17} {s['subject']:<15} {s['minutes']}")


# ---------------------------------------------------------------------------
# Demo (non-interactive — prints sample output and exits)
# ---------------------------------------------------------------------------
def run_demo():
    """Show a full sample report using built-in demo data (no files touched)."""
    demo = [
        {"subject": "Maths", "minutes": 120, "date": "2026-12-01 18:00"},
        {"subject": "Physics", "minutes": 90, "date": "2026-12-02 18:00"},
        {"subject": "Chemistry", "minutes": 45, "date": "2026-12-03 17:30"},
        {"subject": "Maths", "minutes": 60, "date": "2026-12-04 19:00"},
        {"subject": "English", "minutes": 30, "date": "2026-12-05 16:00"},
        {"subject": "Physics", "minutes": 75, "date": "2026-12-06 18:30"},
        {"subject": "Maths", "minutes": 90, "date": "2026-12-07 10:00"},
    ]
    print("Study Session Logger — demo (sample data, nothing saved)")
    print()
    report_summary(demo)
    print()
    print("Weekly total: 510 min (8.5 hours) across 4 subjects.")
    print("Top subject: Maths — 270 min (52.9% of your study time).")
    print()
    print("Tip: run 'python3 study_session_logger.py log Maths 30' to log a real session.")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Log study sessions per subject and see where your time goes.")
    parser.add_argument("--demo", action="store_true",
                        help="Print a sample report and exit (no input needed).")
    sub = parser.add_subparsers(dest="command")

    p_start = sub.add_parser("start", help="Start a live timer for a subject.")
    p_start.add_argument("subject", help="Subject to study, e.g. Maths")

    sub.add_parser("stop", help="Stop the live timer and log the session.")

    p_log = sub.add_parser("log", help="Log minutes manually.")
    p_log.add_argument("subject", help="Subject, e.g. Physics")
    p_log.add_argument("minutes", type=int, help="Minutes studied (e.g. 45)")

    sub.add_parser("summary", help="Show per-subject totals, share and least-studied.")
    sub.add_parser("week", help="Show a summary of the last 7 days.")
    sub.add_parser("list", help="List all logged sessions.")

    args = parser.parse_args(argv)

    if args.demo:
        run_demo()
        return 0

    if args.command == "start":
        start_timer(args.subject)
    elif args.command == "stop":
        stop_timer()
    elif args.command == "log":
        if args.minutes <= 0:
            print("Minutes must be a positive number.")
            return 1
        entry = add_session(args.subject, args.minutes)
        print(f"Logged {entry['minutes']} min of {entry['subject']} on {entry['date']}.")
    elif args.command == "summary":
        report_summary(load_sessions())
    elif args.command == "week":
        report_week(load_sessions())
    elif args.command == "list":
        list_sessions(load_sessions())
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
