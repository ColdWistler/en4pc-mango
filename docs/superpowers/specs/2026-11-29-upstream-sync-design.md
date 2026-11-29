# Upstream sync design — MangoWM port

Date: 2026-11-29

## Intent

Bring the useful work from both upstreams into this MangoWM port without
breaking the Mango backend or the user's local edits. "Best of both" means:
all of the fork point's improvements, plus a small curated set of
compositor-agnostic fixes from the original Hyprland config.

## Goals

1. Merge all 25 commits from `pctrade/end4-pC` `main` (fetched locally as
   `refs/remotes/pctrade/main`) into the `mangowm` branch.
2. Port a curated set of fixes/features from `end-4/dots-hyprland` `main`
   (`refs/remotes/end4/main`) that are safe for MangoWM.
3. Keep Mango-specific services (`services/WM.qml`, `MangoBackend.qml`,
   `MangoConfig.qml`, `MangoKeybinds.qml`, `MangoXkb.qml`, `Xkb.qml`,
   `Keybinds.qml`, `scripts/mango/`) and the Hyprland/Niri fallback paths
   working.
4. Preserve the two uncommitted icon fixes in `modules/ii/bar/ActiveWindow.qml`
   and `modules/ii/bar/Workspaces.qml` byte-for-byte.
5. Leave a reviewable history: one upstream merge commit plus individual,
   clearly-labelled port commits. No push to `origin/mangowm` until the user
   approves the result.

## Non-goals

- Rebasing or re-porting the whole shell onto current `end-4` `main`.
- Porting Hyprland-specific dispatchers, cheatsheet bindings, or compositor
  protocols that MangoWM does not provide.
- Changing Mango's keyboard bindings, `mango-keybinds.conf`, or the shell's
  "Update" button behavior (`f5e521e`).

## Anti-goals (must not happen)

- Losing the Mango quick controls in `services/SettingsQuickControls.qml` or
  the `Keybinds.keybinds`-based launcher search in `services/LauncherSearch.qml`
  when upstream edits those two files.
- Reintroducing the `image-missing` fallback icon in the user's dirty files.
- Replacing this fork with upstream during an update.

## Constraints

- `end4/main` has **no common git ancestor** with this fork and its shell lives
  under `dots/.config/quickshell/ii/`, so a direct merge is impossible and a
  full tree sync would delete most of the Mango work. Only individual patch
  porting is viable.
- `pctrade/main` is 25 commits ahead / 11 behind, touches 23 files, and
  `git merge-tree --write-tree HEAD refs/remotes/pctrade/main` reports **no
  textual conflicts**. Semantic conflicts are still possible in
  `services/LauncherSearch.qml` and `services/SettingsQuickControls.qml`,
  which both sides changed.
- Working tree is dirty (the two icon files above). Do not reset, stash or
  overwrite them; skip any proposed patch that touches them.
- Tooling: Quickshell 0.3.2 and `python3` are installed; `qmllint`,
  `qmlformat`, and `pytest` are not. Python tests use `unittest` and can be
  run with `python3 -m unittest discover -s tests -p 'test_*.py'`.
- Launching `qs` against the live session can disturb the user's desktop;
  only do a smoke run with the user's go-ahead or in an isolated XDG config.

## Approaches

1. **Merge pctrade, then cherry-pick a curated end-4 batch (chosen).**
   Bounded risk: the fork-point merge is mechanically clean, and each end-4
   pick can be reviewed/reverted independently. Cost: not every end-4 change
   arrives, and each pick needs a path-prefix adjustment plus a check that it
   does not rely on Hyprland.
2. **pctrade only.** Smallest and safest, but leaves useful end-4 fixes out.
   Rejected because the user explicitly asked for the best of both.
3. **Re-port Mango onto current end-4 as a new base.** Would capture the most
   upstream code, but requires reapplying thousands of commits' worth of
   changes and risks the Mango backend. Rejected as a separate future project.

## Decisions made here

- Merge with `git merge --no-ff refs/remotes/pctrade/main` on `mangowm` and
  keep a descriptive merge commit message. No rebase of existing history.
- End-4 candidates are limited to small, compositor-agnostic, self-contained
  changes. Starting shortlist (subject to the verification rule below):
  `115e7ee0` (OS name parsing), `6eaa869f` (NotificationItem Qt 6.11 loop),
  `8f9cf67b` (screen corners on multiple monitors), `aa044b45` (safe Booru
  source URL access), `403f7aa6` (escaped clipboard text), `f992294e` (image
  scaling with screen scale), `f6f07d4f` (ColorUtils robustness), `d44bbcfe`
  (QML member override warnings), `329fa312` (waifu.im search), `3e056157`
  (configurable background parallax).
- Selection rule for each candidate: (a) patch applies to this tree with no
  more than a `dots/.config/quickshell/ii/` path-prefix adjustment, (b) the
  change is not already present in the fork, (c) it does not touch Mango-
   specific or Hyprland/Niri dispatch code, (d) it does not touch the two
  dirty files. If a candidate needs real code adaptation, stop and ask the
  user instead of guessing.

## Approved amendment (2026-11-29)

Checking the shortlist against the post-merge tree showed that **none of the
ten listed patches apply cleanly**; contexts have drifted across the unrelated
histories. The only end-4 shell commit newer than the fork point is
`60711681` (move overview search-visibility binding from `OverviewWidget` to
the `overviewLoader`), and it needs a small manual adaptation in this fork's
style-switching `Loader`. The user chose option 1: merge pctrade and manually
port that one refactor. All other end-4 picks are dropped from this project;
end-4-only feature families (keybind cheatsheet, weather bar widgets, `waffle`
panel family) are out of scope here.
- Each accepted end-4 change becomes its own commit labelled with its upstream
  hash. Check the merge and each batch with `git diff`/`git show` review,
  the Python unittest suite, and a Quickshell launch only with user consent.

## Left to the builder (planner)

- Confirm the final end-4 shortlist by checking each patch against this tree;
  drop duplicates and anything that fails the selection rule.
- Decide exact conflict/semantic checks for `LauncherSearch.qml` and
  `SettingsQuickControls.qml`, and how to verify Mango keybind search and
  quick controls afterwards.
- Choose the verification sequence and whether to use a temporary review
  branch or commit directly on `mangowm` (default: directly on `mangowm`,
  no push).
