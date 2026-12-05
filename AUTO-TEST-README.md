# Auto-test wiring — how the 40-question test runs itself

Dec 3, 2026. After any change to the rules (`policy-registry.md`) or the
answer code (`m3_ask.py`), the full 40-question retest runs on its own.

## How it works

1. **Timer** — `m3-auto-test-watch.timer` (systemd, system-wide) fires every
   5 minutes and starts `m3-auto-test-watch.service` (oneshot, runs as user
   `muse`). The laptop has no cron daemon, so systemd is the scheduler.
2. **Watcher** — `auto-test-watch.sh` hashes both watched files and compares
   them with `/home/muse/m3/.auto-test-state`. No change → nothing happens.
   First run with no state file just records the current hashes (no test).
3. **Runner** — on a change, the watcher launches `auto-test-run.sh`
   detached (`setsid nohup ... &`, and the service has `KillMode=process`,
   so the test survives the service stopping). The runner:
   - takes an exclusive lock on `/home/muse/m3/.auto-test.lock` (non-blocking;
     if a test is already running it exits at once — two tests never run);
   - copies `m3_retest7.py` to `/tmp` with a timestamped output name and runs
     it; results land in `/home/muse/m3/auto-retest-<YYYYMMDD-HHMMSS>.txt`;
   - when the run finishes, writes the hashes it actually tested into the
     state file. If a file changed *during* the run, the next watcher tick
     sees the mismatch and runs a follow-up test, so no change goes untested.
4. **Log** — `/home/muse/m3/auto-test.log` records every check that launched
   or skipped a run, with timestamps.

Only when awake: the timer fires only while the laptop is running; a sleeping
laptop simply misses ticks (and `Persistent=true` does not replay a test
trigger — the watcher checks hashes on the next tick instead, so a change
made while asleep is still caught within 5 minutes of waking).

## How to turn it off

- Quick pause (keeps everything installed): `touch /home/muse/m3/.auto-test-disabled`
  (remove the file to resume).
- Full stop: `sudo systemctl disable --now m3-auto-test-watch.timer`
  (re-enable with `sudo systemctl enable --now m3-auto-test-watch.timer`).

## Files

- `/home/muse/m3/auto-test-watch.sh` — the checker (timer target)
- `/home/muse/m3/auto-test-run.sh` — the test runner
- `/home/muse/m3/.auto-test-state` — last tested hashes
- `/home/muse/m3/.auto-test.lock` — flock lock (test in progress)
- `/home/muse/m3/auto-test.log` — watcher + runner log
- `/home/muse/m3/auto-retest-*.txt` — auto-run results
- `/etc/systemd/system/m3-auto-test-watch.service` and `.timer`

## End-to-end verification (Dec 3, 2026) — DONE

A trailing-comment-only change was made to `m3_ask.py` (no behaviour change),
backed up first as `m3_ask.py.pre-autotest-verify`. The watcher detected the
hash change on the next tick (05:48:01 EST) and launched a full retest
(`auto-retest-20261203-054801.txt`, 05:48–06:15, ~27 min — cold model load
after idle, warm-up 181 s, one T1 timeout+retry). **Score: 40/40, M2 PASSED.**
The file was restored from backup while the test ran (md5 back to
54d752eb91aaeed88a88a96c4f0fc519). Because the restore is itself a change, the
watcher correctly fired a second full retest of the restored code
(`auto-retest-20261203-061850.txt`, 06:18–06:34, ~15 min). **Score: 39/40,
M2 NOT passed — one wobble: T2 run 2 totalled Dec-15 due as $12,067.07
instead of $12,067 (7-cent slip, components listed correctly).** After the
second run the state file matched the live files exactly, so no third run
fired. Both runs confirm the wiring: change → test → state update, one test
at a time (flock), detached with logging.
