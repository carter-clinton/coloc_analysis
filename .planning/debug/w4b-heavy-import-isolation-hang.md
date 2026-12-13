---
status: diagnosed
trigger: "tests/ta_r4/test_import_isolation.py::test_m3_conftest_import_still_works child pytest prints '2 passed' but does not exit; killed at 300 s in HEAVY/FULL of Slurm 2752426 and HEAVY of 2756007 (W4b, HEAD 881d78a4); passed in 15.9d/15.9c"
created: 2026-12-13T03:30:00-05:00
updated: 2026-12-13T04:05:00-05:00
---

## Current Focus

hypothesis: CONFIRMED - child hangs in pytest atexit cleanup_numbered_dir rm_rf of older shared-pool basetemps on GPFS
test: done (pid correlation on real artifacts + synthetic reproduction with stack + old-commit control + fix emulation)
expecting: n/a
next_action: return diagnosis (find_root_cause_only; no tracked file edited)

## Symptoms

expected: child `python -m pytest -q -p no:cacheprovider <2 ids>` exits rc 0 within ~1-5 s after "2 passed".
actual: child prints "2 passed in 0.10s|4.09s|4.56s" then stays alive until subprocess.run kills it at 300 s (Popen returncode -9).
errors: subprocess.TimeoutExpired ... timed out after 300 seconds (test_import_isolation.py:30)
reproduction: HEAVY stage of data/r4/tmp/w4b/close_w4b.sh (Slurm 2752426 HEAVY+FULL, 2756007 HEAVY). Not standalone.
started: W4b close runs 2026-12-12; 15.9d/15.9c passed.

## Eliminated

- hypothesis: H1 inherited os.environ leak (PATH etc.) + locked configs / R4-LOCK.json alter a child exit path (lock gate, job_guard, git, R, non-daemon thread)
  evidence: the hang stack is pytest's tmpdir atexit rm_rf; the same slowdown reproduces at 48bed01b (configs unlocked) with a clean env and only a seeded tmp pool; the child pair imports nothing from the lock gate
  timestamp: 2026-12-13T03:55
- hypothesis: H2 leftover process/file lock from an earlier heavy test
  evidence: the only lock involved is pytest's own numbered-dir .lock; no blocking wait, the child is busy in shutil.rmtree
  timestamp: 2026-12-13T03:55
- hypothesis: H3 random filesystem stall unrelated to W4b
  evidence: partly correct (GPFS metadata throughput sets the duration), but the work is deterministic: pytest bulk-deletes previous sessions' basetemps in the exiting child
  timestamp: 2026-12-13T03:55

## Evidence

- timestamp: 2026-12-13T03:25
  checked: tempfile.gettempdir() / TMPDIR
  found: TMPDIR=/share/clintonlab/ckclinto/tmp (set by /etc/profile.d/hpc.sh), i.e. GPFS, shared by login node and every Slurm job. pytest basetemp root = /share/clintonlab/ckclinto/tmp/pytest-of-ckclinto (resolves to /gpfs_common/share01/...).
  implication: every pytest session (parents, nested children, other jobs) shares one numbered-dir pool with keep=3.

- timestamp: 2026-12-13T03:25
  checked: pytest 9.0.3 _pytest/pathlib.py make_numbered_dir_with_cleanup / cleanup_numbered_dir / maybe_delete_a_numbered_dir; LOCK_TIMEOUT=3 days
  found: each session that creates a basetemp registers atexit cleanup_numbered_dir(root, "pytest-", keep=3): every unlocked pytest-K with K <= max-3 is renamed to garbage-<uuid> (with a fresh .lock holding the pid) and rm_rf'd synchronously, in the exiting process, after the terminal summary is printed.
  implication: a child that uses tmp_path (the m3 probe does) can spend arbitrary time at exit deleting a previous session's basetemp.

- timestamp: 2026-12-13T03:25
  checked: ls --full-time of pytest-of-ckclinto and garbage-*/.lock (content = pid)
  found: four interrupted deletions remain:
    garbage-d85d6dc1 .lock 18:34:23 pid 3138354, contents of pytest-3340 -> 2752426 HEAVY (17:27-19:26) timeout child
    garbage-18ec01e6 .lock 20:43:10 pid 3249913, contents gate1 18:58 (2752426 HEAVY basetemp) -> 2752426 FULL (19:26-22:07) timeout child
    garbage-0a6ec34b .lock 22:13:23.63 pid 1322840, contents of pytest-3344 (2752426 FULL basetemp); pytest-3347 created 22:13:23.49; dir mtime 22:14:48 -> the login-node manual run that "hung ~90 s" then was stopped
    garbage-1630484c .lock 23:47:09.22 pid 1355008, contents of pytest-3369 (2756007 QUICK basetemp); pytest-3372 (the child's own basetemp) created 23:47:09.15 -> 2756007 HEAVY timeout child (killed 23:52:09; dir mtime 23:52:06)
  implication: each of the four hang windows has exactly one interrupted rm_rf started by the child at exit. 2756007 FULL passed because its children (pytest-3374/3375, 01:54:51/57) only had the (smaller) 2756007 HEAVY basetemp to delete (pytest-3370/3371 are gone) -> 91.7 s.

- timestamp: 2026-12-13T03:28
  checked: junit duration of test_m3_conftest_import_still_works across data/r4/tmp/**/*.xml
  found: 17-38 s (15.7/15.8), 39-58 s (15.9, 15.9c, 15.9d), 75 s, 94 s (15.8b), then 300.1 s (W4b r1) and 91.7 s (W4b r2 FULL). Standalone ~1 s. Test comment notes 68.7 s on 2026-11-04.
  implication: the test has always paid tens of seconds of exit-time deletion in suite runs; the W4b failure is the tail of a long-standing, growing, environment-dependent cost, not a new code path.

- timestamp: 2026-12-13T03:40
  checked: .lock pid inside each killed child's basetemp vs .lock pid inside each garbage-* dir
  found: 3138354, 3249913, 1322840, 1355008 match pairwise (pytest-3343/3345/3347/3372 <-> garbage-d85d/18ec/0a6e/1630). Normal-exit children 3374/3375 left no lock.
  implication: at the moment of each kill, the killed child was inside maybe_delete_a_numbered_dir/rm_rf for that garbage dir. Direct evidence for the real hangs.

- timestamp: 2026-12-13T03:45
  checked: synthetic repro. TMPDIR=scratch pool with an unlocked pytest-1 (30k files) + pytest-2..4; child pair + faulthandler.dump_traceback_later plugin armed at pytest_unconfigure
  found: '2 passed in 4.96s', wall 50 s; stack every 3 s = atexit cleanup_numbered_dir -> try_cleanup -> maybe_delete_a_numbered_dir -> rm_rf -> shutil.rmtree. Control without seed: 4 s.
  implication: mechanism reproduced; the duration scales with the file count of older basetemps.

- timestamp: 2026-12-13T03:55
  checked: real test_m3_conftest_import_still_works with the seeded pool at HEAD 881d78a4 and at 48bed01b (git worktree in scratchpad, removed afterwards)
  found: 62.88 s at HEAD, 55.35 s at 48bed01b
  implication: not a W4b regression; commit-independent

- timestamp: 2026-12-13T03:57
  checked: child pair with --basetemp=<private dir> on the seeded pool
  found: '2 passed in 0.21s', wall 1 s, seeded pool untouched
  implication: a private basetemp removes the exit-time cleanup (given basetemp skips make_numbered_dir_with_cleanup)

- timestamp: 2026-12-13T04:00
  checked: residue sizes; other nested-pytest tests
  found: garbage-0a6ec34b 152,250 files/3.4G, garbage-18ec01e6 12,104/363M, garbage-1630484c 14,480/220M remain; pytest-3373 (2756007 FULL basetemp, unlocked) is pending deletion by the next session. tests/m3/test_fire_runbook_pins.py:309 also spawns a nested pytest (no timeout) and has the same latent exposure.
  implication: hazard recurs once the garbage locks expire (2026-12-15 18:34-23:47) unless the pool is cleaned or isolated

## Resolution

root_cause: The nested child pytest in test_m3_conftest_import_still_works uses tmp_path, so it creates a numbered basetemp in the shared GPFS pool $TMPDIR/pytest-of-ckclinto (TMPDIR=/share/clintonlab/ckclinto/tmp, shared by the login node and all jobs). After it prints its summary, its atexit cleanup_numbered_dir (pytest 9.0.3, keep=3) synchronously rm_rf's every unlocked older basetemp. Those include the 10^4-10^5-file basetemps of the preceding QUICK/HEAVY/FULL sessions. On GPFS this took >300 s, so subprocess.run SIGKILLed the child. Test-harness/environment only. No W4b change involved (reproduces identically at 48bed01b). The test's suite-run duration has been 17-94 s for months for the same reason.
fix: (proposed, NOT applied) test: give the child a private basetemp, e.g. add tmp_path to the test and pass "--basetemp", str(tmp_path / f"child{i}") in the subprocess argv. Optional runner hardening in close_*.sh: export TMPDIR to a per-job node-local dir (e.g. mktemp -d /tmp/ckclinto_pytest.XXXX, rm -rf at END) so nested children never share the global pool. One-time housekeeping by the user: remove garbage-* and stale pytest-33xx in /share/clintonlab/ckclinto/tmp/pytest-of-ckclinto while no pytest is running.
verification: (for the fix) seed a scratch TMPDIR pool with an unlocked 30k-file pytest-1 + pytest-2..4 and run the test with TMPDIR=<that pool>. Pre-fix: ~55-63 s and pytest-1 deleted. Post-fix: <5 s and pytest-1 untouched. Then run the HEAVY stage once.
files_changed: []
