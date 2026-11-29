# Upstream Sync Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bring all pctrade/end4-pC `main` changes into the MangoWM port, plus one manually adapted end-4 overview fix, without touching the user's local edits.

**Architecture:** Merge pctrade's `main` into `mangowm` with `--no-ff`, verify the two Mango-adapted files that upstream also touched, then manually port end-4 commit `60711681` (move overview search-visibility binding to the Loader). No rebase, no push, no other end-4 picks.

**Tech Stack:** Git, Quickshell/QML (`qs` 0.3.2), Python 3 `unittest`.

**Spec:** `docs/superpowers/specs/2026-11-29-upstream-sync-design.md` (including the 2026-11-29 approved amendment).

## Global Constraints

- Work on branch `mangowm`; **do not push** to `origin/mangowm` until the user approves the result.
- Do not rebase existing history; use a `--no-ff` merge commit for pctrade and one commit for the overview port.
- The two uncommitted icon edits must remain byte-identical: `modules/ii/bar/ActiveWindow.qml` hash `c92078eadd75f1c7922a356f5ddb960f0485bc0f`, `modules/ii/bar/Workspaces.qml` hash `8354ad0291e09fc9c9e5c8467f4981c1a0274f8a` (working-tree hashes from `git hash-object`).
- Skip all end-4 candidates other than `60711681`; do not attempt to port cheatsheet, weather-bar widgets, or the `waffle` panel family.
- Do not launch Quickshell against the live session without the user's explicit go-ahead.
- Verification tools available: `qs` 0.3.2 and `python3`; `qmllint`, `qmlformat`, and `pytest` are not installed.

## Review Focus

- **Uncommitted icon fixes could be lost by a merge or staging mistake.** Pinned in Task 1 step 5 and Task 3 step 2 by the exact `git hash-object` values above.
- **Upstream `LauncherSearch.qml` could reintroduce Hyprland dispatch and break Mango keybind search.** Pinned in Task 1 step 4: `Keybinds.keybinds` and `GlobalStates.wallpaperSelectorOpen` present, `Hyprland.dispatch` absent.
- **Upstream `SettingsQuickControls.qml` could drop the Mango quick controls.** Pinned in Task 1 step 4: exactly 60 `"mango:` entries remain.
- **Overview must stay hidden while the user is typing in search, in both the default and Niri styles.** Pinned in Task 2 steps 1 and 3 by the `visible: (panelWindow.searchingText == "")` binding living on the `overviewLoader` only.
- **Icon-theme manager scripts must keep working after the merge.** Pinned in Task 1 step 6 and Task 3 step 3 by 32 passing Python unittests.

---

### Task 1: Merge pctrade/end4-pC main into mangowm

**Files:**
- Modify (via merge): `services/LauncherSearch.qml`, `services/SettingsQuickControls.qml`, plus the other 21 files changed by pctrade `main`.
- Commit: `docs/superpowers/specs/2026-11-29-upstream-sync-design.md`, `docs/superpowers/plans/2026-11-29-upstream-sync.md`.
- Test: inline shell assertions below (no new test files).

**Interfaces:**
- Consumes: `refs/remotes/pctrade/main` (local fetch already done; tip `fdbcc083`).
- Produces: merge commit on `mangowm` with parents `53ecfaac` and `fdbcc083`; file state used by Task 2.

- [ ] **Step 1: Record the baseline working-tree state**

Run from the repo root:

```bash
git status --short
git hash-object modules/ii/bar/ActiveWindow.qml modules/ii/bar/Workspaces.qml
```

Expected: only ` M modules/ii/bar/ActiveWindow.qml`, ` M modules/ii/bar/Workspaces.qml`, and `?? docs/`; hashes are `c92078eadd75f1c7922a356f5ddb960f0485bc0f` then `8354ad0291e09fc9c9e5c8467f4981c1a0274f8a`.

- [ ] **Step 2: Commit the design and plan documents**

```bash
git add docs/superpowers/specs/2026-11-29-upstream-sync-design.md docs/superpowers/plans/2026-11-29-upstream-sync.md
git commit -m "docs: add upstream sync design and plan"
git status --short
```

Expected: commit contains exactly those two files; `git status --short` shows only the two icon edits.

- [ ] **Step 3: Stage the upstream merge without committing it**

```bash
git merge --no-ff --no-commit refs/remotes/pctrade/main
git status --short | grep -E '^(UU|AA|DD|AU|UA|DU|UD)' || echo "no conflicts"
```

Expected: merge succeeds with no conflict markers; output contains `no conflicts`. The two icon edits remain unstaged.

- [ ] **Step 4: Verify Mango behavior survived the upstream edits**

```bash
grep -n 'Keybinds.keybinds' services/LauncherSearch.qml
grep -n 'GlobalStates.wallpaperSelectorOpen' services/LauncherSearch.qml
grep -n 'Hyprland.dispatch' services/LauncherSearch.qml
grep -c '"mango:' services/SettingsQuickControls.qml
```

Expected: first two commands find exactly one line each (`Keybinds.keybinds` at about line 466, `GlobalStates.wallpaperSelectorOpen` at about line 113); third prints nothing; fourth prints `60`. If any check fails, stop and report instead of guessing a merge resolution.

- [ ] **Step 5: Verify the user's dirty icon files are untouched**

```bash
git hash-object modules/ii/bar/ActiveWindow.qml modules/ii/bar/Workspaces.qml
```

Expected: same two hashes as Step 1.

- [ ] **Step 6: Run the Python test suite**

```bash
cd tests && python3 -m unittest discover -s icon_theme_manager -p 'test_*.py'
```

Expected: `Ran 32 tests ... OK`.

- [ ] **Step 7: Commit the merge**

```bash
git commit -m "Merge pctrade/end4-pC main into mangowm: dock tooltips, previews and launcher omni-search"
git log -1 --format='%P'
```

Expected: two parent hashes, `53ecfaac...` followed by `fdbcc083...`.

### Task 2: Port end-4 overview visibility refactor (60711681)

**Files:**
- Modify: `modules/ii/overview/Overview.qml` (post-merge Loader block, around lines 142–163).

**Interfaces:**
- Consumes: merged tree from Task 1.
- Produces: one commit with the search-visibility binding on the Loader; no later task depends on new symbols.

- [ ] **Step 1: Write the failing check for the desired binding location**

```bash
grep -n -C2 'visible: (panelWindow.searchingText == "")' modules/ii/overview/Overview.qml
```

Expected: two matches, inside `OverviewWidget` and `NiriOverview`, none on the `Loader` with `id: overviewLoader`. The upstream change has not been applied yet.

- [ ] **Step 2: Move the binding to the Loader**

In `modules/ii/overview/Overview.qml`, add `visible: (panelWindow.searchingText == "")` to the `Loader` with `id: overviewLoader` (after its `active:` line), and delete the `visible: (panelWindow.searchingText == "")` lines from both the `OverviewWidget` and `NiriOverview` components inside it. Keep the `sourceComponent` style switch unchanged; do not change `GlobalStates.overviewOpen` handling. This is the manual adaptation of end-4 commit `60711681` to this fork's two-component Loader.

- [ ] **Step 3: Verify the port**

```bash
sed -n '140,165p' modules/ii/overview/Overview.qml
grep -c 'visible: (panelWindow.searchingText == "")' modules/ii/overview/Overview.qml
git diff --check
```

Expected: the `Loader` block shows `visible:` on the Loader and neither component has its own copy; `grep` prints `1`; `git diff --check` prints nothing.

- [ ] **Step 4: Run the Python test suite**

```bash
cd tests && python3 -m unittest discover -s icon_theme_manager -p 'test_*.py'
```

Expected: `Ran 32 tests ... OK`.

- [ ] **Step 5: Commit the port**

```bash
git add modules/ii/overview/Overview.qml
git commit -m "fix(overview): move search-visibility binding to loader (end-4 60711681)"
```

Expected: one file changed, one commit created.

### Task 3: Final verification and handoff

**Files:**
- No file changes; verification only.

**Interfaces:**
- Consumes: commits from Tasks 1 and 2.
- Produces: verified `mangowm` HEAD, left unpushed for the user to review.

- [ ] **Step 1: Inspect the resulting history**

```bash
git log --oneline --decorate -5
```

Expected: the overview port commit, the pctrade merge commit, then the pre-existing `53ecfaa` merge and its parents; `origin/mangowm` still points at `53ecfaa` (not pushed).

- [ ] **Step 2: Confirm only the user's original edits remain uncommitted**

```bash
git status --short
git hash-object modules/ii/bar/ActiveWindow.qml modules/ii/bar/Workspaces.qml
```

Expected: status lists only the two modified icon files; hashes match the Global Constraints values.

- [ ] **Step 3: Re-run the Python test suite**

```bash
cd tests && python3 -m unittest discover -s icon_theme_manager -p 'test_*.py'
```

Expected: `Ran 32 tests ... OK`.

- [ ] **Step 4: Ask before any live smoke test**

Ask the user whether to launch the shell for a visual smoke test. If they decline, skip this step. If they approve, run `qs -p /home/soggygenus/en4pc-mango --no-duplicate`, confirm it starts without QML errors in its log, then stop it; do not leave it running or alter their session config.

- [ ] **Step 5: Hand off**

Report the two new commits, the test results, and that nothing was pushed. Do not run `git push` or merge anything else.
