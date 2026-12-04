"""Run the trading jobs from this Windows computer (Task Scheduler), the way the GitHub workflows did.

  python local_run.py morning   # 9:20 ET: daily crossover backup, intraday models, daily crossover
  python local_run.py flatten   # 14:50 ET: take over an open intraday trade and close it at 15:55

Same commands as .github/workflows/intraday.yml and intraday-flatten.yml: intraday.py --scheduled
only acts on the first start between 8:40 and 10:30 ET each day, and bot.py --scheduled only once a
day between 9:30 and 12:00 ET, so a repeated or late start does nothing.
Each job keeps the computer awake while it runs, waits for the other job to finish (the morning job
can watch a trade until 14:55), pulls the repo first and pushes the journal, state and log after.
Output goes to local_run.log (not in git). Secrets come from .env as usual.
"""
import ctypes
import datetime
import os
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(REPO, "local_run.log")
LOCK = os.path.join(REPO, "local_run.lock")
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW: no console window that could be closed by accident
SAVED = ["trades_state.json", "trade_journal.md", "lessons.md", "bot.log"]
JOBS = {
    "morning": [["bot.py", "--scheduled"], ["intraday.py", "--scheduled"], ["bot.py", "--scheduled"]],
    "flatten": [["intraday.py", "--flatten", "--scheduled"]],
}


def note(text):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {text}\n")


def run(cmd):
    with open(LOG, "a", encoding="utf-8") as f:
        result = subprocess.run(cmd, cwd=REPO, stdout=f, stderr=subprocess.STDOUT,
                                creationflags=NO_WINDOW)
    if result.returncode:
        note(f"exit code {result.returncode}: {' '.join(cmd)}")
    return result.returncode


def keep_awake():
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # CONTINUOUS | SYSTEM_REQUIRED
    except Exception as e:
        note(f"could not keep the computer awake: {e}")


def take_lock(wait_minutes=120):
    """One job at a time (like GitHub's concurrency group). A lock older than 7 hours is stale."""
    deadline = time.time() + wait_minutes * 60
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            return True
        except FileExistsError:
            if time.time() - os.path.getmtime(LOCK) > 7 * 3600:
                os.remove(LOCK)
                continue
            if time.time() > deadline:
                return False
            time.sleep(20)


def save(job):
    for name in SAVED:
        if os.path.exists(os.path.join(REPO, name)):
            run(["git", "add", name])
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=REPO, creationflags=NO_WINDOW).returncode == 0:
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M ET")
    title = "Intraday run" if job == "morning" else "Intraday flatten"
    run(["git", "commit", "-q", "-m", f"{title} {stamp} (this computer)"])
    run(["git", "pull", "-q", "--rebase", "--autostash"])
    run(["git", "push", "-q"])


def main():
    job = sys.argv[1] if len(sys.argv) > 1 else ""
    if job not in JOBS:
        sys.exit(f"usage: python local_run.py {'|'.join(JOBS)}")
    keep_awake()
    note(f"===== {job} job started (pid {os.getpid()}) =====")
    if not take_lock():
        note(f"{job}: the other job still holds {LOCK} after 2 hours; giving up.")
        return
    try:
        run(["git", "pull", "-q", "--rebase", "--autostash"])
        python = sys.executable.replace("pythonw.exe", "python.exe")
        for args in JOBS[job]:
            run([python, "-W", "ignore", *args])
        save(job)
    except Exception as e:
        note(f"{job}: failed: {e!r}")
    finally:
        os.remove(LOCK)
        note(f"===== {job} job finished =====")


if __name__ == "__main__":
    main()
