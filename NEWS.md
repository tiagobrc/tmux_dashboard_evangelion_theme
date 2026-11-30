# tmux-dashboard news

## 2026-11-29: claude-continue, a command to paste from the wake gate

- **`claude-continue <id>`**: a fresh session on a thread, in this terminal - the session browser's Enter then n as
  one command. The wake gate now prints it (`/exit, then:  claude-continue bd4f82da`) instead of the browser key
  sequence, and keeps the held prompt (`~/.claude/dash/wake-gate/<id>.prompt`), which the fresh session gets as your
  request after reading the note. The "(cont.)" suffix no longer stacks on its title.

## 2026-11-29: tabs use the whole bar; recent tabs in red

- **Tabs**: the room kept for status-right is its measured width now (+4), not a fixed 38 cells - on lucille that
  was 26 cells, two or three tabs, given away. "+N older" no longer counts the current tab when it is drawn from the
  older ones, so the number is what is actually hidden.
- **Tab age**: a tab worked in during the last 15 minutes is red bold (ATTN `fresh`), not white bold.
- **MAGI**: fixed the panel flashing an error for a moment ("deque mutated during iteration"): the SentinelOne log
  reader thread appended while the panel counted the last minute; both now take a lock.
- **Tab age**: a tab whose turn finished and that you have not looked at yet (`@claude_state` done) is bold in the
  done colour (green), at any age, instead of red; it goes back to red or grey once you have seen it.
- **Hot tabs stay put**: among the red tabs the order is the order they turned hot (`@hot_since`, newest first), so
  a background turn ending no longer shuffles them; a cold tab turning hot goes in front of them.

## 2026-11-29: disk throughput and the SentinelOne agent in MAGI

- **BALTHASAR** shows disk read and write across all disks, from the IOBlockStorageDriver byte counters through IOKit
  (ctypes, 0.2 ms a sample; a forked `ioreg` took 40 ms).
- **CASPER** has a SentinelOne row: a `log stream` of the agent's processes, counted over the last minute - checks,
  files fingerprinted ("Limited hash ... for path") and their folder; idle, checking, or scanning from 300 files a
  minute. The agent hides its own CPU and memory and `sentinelctl` needs root, so its log is the one view without
  privileges. The stream runs only while the panel is on screen. Seen on day one: most fingerprints were the Claude
  Code binary itself, re-run by its tools.

## 2026-11-29: wake-cost gate

- **`claude-wake-gate`** (UserPromptSubmit): the first prompt of a cold spell to a session that would cost at least
  `WAKE_GATE_USD` (2) to wake is held back with the cost, the step price after it and the cheaper way (a fresh session
  from its note or a digest). The prompt goes to the tmux buffer `wake-gate` (prefix ] pastes it); sending again wakes
  the session. Priced with `claude_sessions.context()` from the transcript's last response, ~60 ms. Slash commands and
  anything it cannot price pass. Its window is set back from "working" to "seen".
- **Tabs**: the current tab counts at its full width, and the strip is refitted on every window switch.

## 2026-11-29: MAGI consensus, no black space

- **MAGI consensus** at the right end of the status bar (`MAGI 承認`, the worst unit and why, or `◇ MAGI 不明` when
  stale), from `@magi_m/b/c`, `@magi_why` and `@magi_at`, which `magi-panel` sets on a change and every minute. A
  hidden panel keeps sampling (every 5 s) and scanning (every 30 s) but does not draw. Click it for the dashboard.
- **Rows follow content.** `slurm-panel` and `local-jobs-panel` report the rows their content needs (`dashlib.want`);
  `tmux-dash-layout` sizes their row to it (4-12) and gives what it frees to the MAGI pane. A changed need re-fits the
  dashboard after holding 20 s.
- **MAGI**: in landscape MELCHIOR over BALTHASAR beside CASPER, so the charts keep their portrait proportions (at
  most 8 rows, `CHART_MAX`; side by side at full height they became towers); charts scaled to their own peak, 10 minutes kept and saved across
  restarts (`shared/magi-hist.json`); a memory chart in BALTHASAR's spare rows; two cells per core where there is room;
  the split between units depends only on the pane size, so frames no longer move as processes come and go; CASPER
  fills its free rows with the next-biggest consumers.
- **Usage pane**: the rows under the month chart show where this month's money went - by model, project block and
  session, a bar each as a share of the month (`spend_breakdown`, in the counting thread).
- **Open threads** in the sessions pane's free rows: open handoff notes, newest first, with their next step.
- **The wheel** no longer scrolls dashboard or session-browser panes into copy mode.

## 2026-11-29: the MAGI system panel, tabs by recent work

- **MAGI system panel** (`magi-panel`) replaces btop in the dashboard: MELCHIOR·1 (compute), BALTHASAR·2 (memory and
  storage) and CASPER·3 (who is using the machine, by Claude window), each with a verdict. Stdlib only: per-core ticks
  and memory from the Mach host calls, pressure and swap from sysctl, 64-bit interface counters, statvfs, the sensors
  pane's macmon sample (now published to `shared/macmon.json`) and one shared `ps` every 10 s. `tmux-dash-layout`
  sizes the system pane by what runs in it: MAGI takes 14-24 rows where btop took 24-30 (the rest goes to the sessions
  list) and keeps a 3-line strip where btop was parked on one row. `DASH_SYSTEM=btop` brings btop back.
- **Tabs by recent work.** `tmux-tabs` orders each session's tab strip by `@work_at` (prompt, end of turn, permission,
  error; seeded from the session registry), coloured and shortened by age, with "+N older" and its menu
  (click, or `prefix O`). Window numbers never change.
- Tab titles drop Claude's idle `✳`.
- A plain `set-hook -g client-attached` later in `tmux.conf` wiped the hooks at other indexes; it now sets `[0]`.

## 2026-11-29: which session needs you

- **The hook.** `claude-state-hook` runs on Claude Code's prompt, permission, notification, tool, stop and session
  events and sets the tmux window option `@claude_state`: `working`, `blocked` (a permission prompt or question),
  `done` (finished, not looked at), `error`, or `seen`. It is plain `sh`, makes at most one tmux call per event, prints
  nothing and always exits 0 (~20 ms). `install.sh` adds it beside the hooks already in `~/.claude/settings.json`.
- **Tabs** show `▲` / `✘` / `●` before the number; the number is tinted by context size (`@claude_ctx`).
- **status-right** lists every window that needs you across all tmux sessions, as pure tmux formats (`#{S:#{W:…}}`),
  so it changes the moment the hook fires, with no polling.
- **`prefix a`** (`tmux-claude-next`) jumps to the next one: permission prompts, then errors, then finished turns,
  oldest first.
- **Seen.** Switching to a window marks a finished or failed turn seen (`session-window-changed` and
  `client-session-changed` hooks); a permission prompt stays until answered.
- **The sessions pane** sorts these sessions first and counts them in its title ("2 need you").
- **The wheel over the status bar no longer switches windows.** tmux's default `WheelUpStatus` / `WheelDownStatus`
  moved one tab per notch, so a trackpad brush over the tab strip landed several tabs away.

## 2026-11-29: bug sweep

- **Sensors.** macmon now and then returns another sensor's value for the power draw (3539 W and 990 W were seen on a
  ~40 W Mac Studio). One such sample set the peak and flattened the power sparkline for the 27 minutes it stayed in the
  history. Readings of 1000 W or more are dropped, the peak sits on the `Pwr` line, and the cpu/gpu/ram row shows only
  when its parts add up to 1 W or more (macmon reads ~0 for them on an M3 Ultra; 0.1 W of noise made it flicker). A fan
  without a maximum no longer turns the whole pane into an error.
- **Wide characters.** One width rule for every panel (`dashlib.cw`, `cells`, `cut`, `fit`): the emoji variation
  selector and the zero-width joiner take no cell. Spotify clipped titles by characters and never cut its lines, so a
  Japanese title wrapped and scrolled its 2-row pane. The slurm, weather and local-jobs panels cut by cells too, and
  end a cut line in `…`.
- **`tmux-dashboard`.** Flags may come anywhere (`tmux-dashboard -d main` made a session called `-d`), and an explicit
  index that is taken inserts before it, as `tmux-sessions-window` does, instead of failing. The default slot follows
  `base-index`.
- **Local jobs.** A registry file whose pid now belongs to another process no longer claims that process's jobs, and a
  bad `localjobs.state` is ignored instead of crash-looping the pane.
- **SLURM.** A failed cache write no longer leaves the poll lock behind (all dashboards stopped polling for 180 s), and
  a short `squeue` line no longer raises on every frame.
- **Layout.** tmux calls under the layout lock time out after 5 s, and the lock is waited on for at most ~30 s, so one
  hung call cannot queue every later resize behind it.
- **Resizes.** The sessions and usage panes redraw at the new size when a resize lands mid-frame, instead of at the
  next tick.
- **Weather.** The day rows line up whatever the digits.

## 2026-11-11: the newest rate-limit reading wins, not the highest

- **Limits.** After a free reset of the weekly allowance the pane read 16% while `/usage` said 2%. Each session's
  status line reports the limits it saw on its *last API response*, and it keeps re-reporting them, under a fresh save
  time, for as long as it is open. The pane resolved the disagreement by taking the highest percentage of the window,
  which is right while usage only grows - but a free reset empties the window without moving its reset time, and from
  then on the highest reading is the stalest one (here: 16% from a session idle since the night before, against 2%
  from the sessions that had run since).
- `claude-statusline` now records when each reading was first seen (`_limits_seen_at`, carried over while the reset
  time and the percentage do not change) and the pane takes the most recent one. The highest still wins among readings
  of the same age, and while no snapshot carries a stamp.
- `install.sh` ages the snapshots already on disk from each session's last response, so the pane is right immediately
  instead of after the next reading.
- `tests/test_limits.py` and `tests/test_statusline.py` cover both, including the free reset and the old behaviour
  where nothing is stamped.

## 2026-11-06: the month's pace follows the last 7 days

- **Pace.** The projection for the month was `month to date / days gone x days in the month`. Spending raised it at
  once, but stopping lowered it by only 1/days-gone a day, so it read as a number that only goes up: ten idle days
  into a $682 month it still claimed $1,301.
- It is now `month to date + the daily rate of the last PACE_WINDOW_DAYS days (7) x the days left`, with today counted
  only for the part of it that has gone, so a quiet morning does not fake a collapse in the rate. Stopping now brings
  it down day by day and a whole idle window lands it on the month to date. `PACE_WINDOW_DAYS=0` restores the average.
- `claude_sessions.spend_daily()` gives the spend index by day without `build()`, so the panel's cheap refresh - the
  one it uses while nobody is looking - stays cheap.

## 2026-10-26: no gap in this month's bar, portrait rows split in half

- **Spend by month.** This month's projection is drawn in a faded accent instead of `░`. With `░` there was a gap: the
  spend to date ends inside a cell (`▁` fills only its bottom eighth), and the shading only started on the row above.
  The faded colour is a background too, so it fills the rest of that cell. Its top is now drawn to the eighth, like the
  spend itself; before, it was rounded up to a whole row.
- `dash-theme` writes the theme's background to `colours.json`, to fade the accent into. Without it, black.
- **Portrait layout.** Every row now splits in half (59 | 59 on a 119-column screen), so the borders line up. Before,
  SLURM took 55% and sensors 58 columns. Under 66 columns, SLURM's finished jobs drop the word "ended" before their
  time, so the time still fits.

## 2026-10-23: personal defaults out of the code

- **Topics.** The built-in topic rules for sessions started in `~` are now a generic set. Your own go in
  `~/.config/tmux-dashboard/topics` (`claude-session-index --print-topics` gives a starting file).
- **`SESSION_CODES`.** Experiment-code prefixes beyond Exp, Gen, Cyt and Seq are set in the config, spelled as they
  should appear (`SESSION_CODES=TC,LM`). Before, they were in the code.
- **Weather.** The default location is the centre of New York; set `WEATHER_LAT`/`WEATHER_LON` for yours.
- The README clones over https, which needs no GitHub key.

## 2026-10-22: spend by month as bars, theme screenshots

- **Spend by month.** The usage pane draws each month's spend as bars when it has 7 rows to spare: on a portrait
  screen, between its text and the clock.
  - The bars are in the theme's accent colour (MAGI orange), each with its total above it.
  - This month is solid up to today and shaded (`░`) up to its pace. `MONTH_BUDGET_USD` is a red dotted line.
  - The month bars come before the 7-day bars, which now need 9 more rows: the 7 days are in the spark line already.
  - The wide dash's usage pane has 4 rows, so the month bars never show there.
- **Theme screenshots.** The README shows MAGI, EVA-01, EVA-02 and default side by side, plus a portrait dash
  (119x94, a portrait monitor) where the usage pane has room for the month bars.
  - `demo/make-screenshots` themes its sandbox with `dash-theme`'s tmux and btop code only, aimed at the fake HOME and
    the demo tmux server. The iTerm, VS Code and shell-colour steps never run.
  - Before changing anything, it checks that every file it would write is inside the fake HOME.
  - The demo now has eight months of made-up history, so the month bars have something to show.
  - Block characters are drawn as filled boxes, as iTerm draws them, so bars have no gaps between rows.
  - It takes about 5 minutes.

## 2026-10-22: spend index size, a shorter README, screenshots

- **Spend index size.** The usage pane's last line shows what counting spend takes:
  `spend index 7.1 MB per process · file 1.0 MB · 6.8k responses not yet summed`.
  - The memory is measured by walking the index's objects (`claude_sessions.spend_index_size()`). It matches
    tracemalloc to 0.01 MB, takes 27 ms, and is redone only after the index changed.
  - Each process that shows spend holds its own copy: the sessions pane, the usage pane and the browser, per
    dashboard.
- **README.** It is rewritten as short sections, tables and one-line bullets. The internals moved to
  `docs/how-it-works.md`.
- **Screenshots.** `demo/make-screenshots` makes them in about 100 s, from a sandbox with made-up data.
  - The sessions, jobs, SLURM queue and music are invented, under a fake HOME and a private tmux server
    (`tmux -L dashdemo`). `ssh` and `osascript` are stubbed, so the cluster and Spotify are never contacted.
  - btop shows only cpu and memory: its process list would show real command lines, and its net box the IP address.
  - It refuses to write a frame showing your user name or home folder.
  - It needs Google Chrome, and installs pyte into a venv in its work folder.

## 2026-10-22: spend index v3, sums instead of every response

- **What changed.** A transcript left unwritten for an hour (`FREEZE_AFTER`) is folded into token sums by day and
  model, plus an 8-byte hash of each response id. The index no longer keeps every response.
  - A session resumed later is read on from where it stopped, and its new responses are added on top of the sums.
  - A response copied into another transcript (a fork, a continuation, a subagent file) is recognised by its hash and
    counted once, at its largest token counts.
  - A transcript Claude Code purged keeps its sums and its hashes, since a copy of its responses can outlive it. So
    does the older version of a transcript that was replaced or truncated (kept as `path#inode`).
- **Memory.** Per process: 22.6 MB before, now 1.8 MB with everything frozen, plus the responses of the sessions
  written in the last hour (7 MB on a busy afternoon). It still grows with history, but by 16 bytes a response (its
  hash) instead of about 900: about 4 MB a year per process at October's rate, instead of about 240 MB. The index file
  went from 2.3 MB to 0.9 MB, and a panel's first count after a restart from 4.8 s to 0.1 s.
- **Same numbers.** Monthly totals, every session's total, and spend by day, week and model are identical to v2 to the
  cent. Tested on a snapshot of every transcript: a fresh build, a migration from v2, everything frozen,
  nothing frozen, a second process, a session resumed after freezing (with a copy from another session), two
  processes merging each other's writes, a purged transcript, a changed long-prompt threshold, and three processes
  starting at once. An independent review added a fuzzer: three processes, random writes, idling, freezes, merges,
  lock timeouts, restarts, purges and replaced files, checked against the old code after every step: 2,000 runs, all identical.
- **Changed on purpose.** In `spend_breakdown` (today's top session, `claude-session-index --weekly`), a response two
  sessions hold now counts for the oldest transcript, the session that made the API call; it used to be split evenly.
  On one day's data that moved a few dollars between sessions.
- **Safety.**
  - Writes and freezes hold `~/.claude/dash/spend-index-v3.lock`, and a freeze first folds in what other processes
    wrote, so two transcripts never both count one response.
  - A day-old copy, `spend-index-v3.json.bak`, is kept: the sums of purged transcripts exist only in the index.
  - When a long-prompt price threshold changes, the frozen transcripts still on disk are read again.
- **Upgrade.** The first run starts from `spend-index-v2.json`, so no transcript is read again. After that,
  `spend-index-v2.json` is not used and can go to a holding folder with v1.
- **Transcripts kept a year.** The recommended `cleanupPeriodDays` is now 365, not 3650. At October's rate that is
  about 1.3 GB of transcripts a month, about 16 GB a year. The index only reads transcripts; it never changes or
  deletes them.

## 2026-10-22: efficiency, layout and session-browser review

### Efficiency

- **Nobody looking, no work.** Every panel and the session browser pause while no tmux client shows their window,
  and skip frames that did not change. The check, `dashlib.visible()`, is one `tmux list-windows` every 2 s, shared by
  all panels. The web mirror counts as looking. Measured:
  - Two dashboards together used about 25% of a core around the clock. Each now uses about 1.7% of a core while
    viewed and about 1.0% while hidden.
  - About 375 process spawns per minute are gone.
- **One fetch for every dashboard** (`dashlib.shared`):
  - local jobs: one `ps` every 10 s;
  - Spotify: every 15 s while playing (sooner near the end of a track, never under 5 s), every 30 s when paused or
    closed;
  - SLURM: one cache already shared by all dashboards.
- **Spend index v2** (`~/.claude/dash/spend-index-v2.json`). It is kept in memory and written at most every 10 min,
  down from about 27 GB of rewrites a day to about 0.3 GB. Each transcript is read on from where the last read
  stopped. The browser's `build()` went from 0.074 s to 0.008 s.
- **Panels:**
  - sensors: macmon every 4 s, iSMC every 15 s, and macmon is stopped while the window is hidden.
  - dash-btop: its watchdog waits on a FIFO instead of polling.
  - clock: draws once a minute, and at once on resize or a theme change.
  - btop: `update_ms = 4000` is recommended.
- **`claude-statusline`:** starts with `python3 -S`, writes no temp files, and never fails on bad input.

### Layout

- **`tmux-dash-layout`, rewritten.** It takes the first of four layouts that fits; on a portrait screen it tries tall
  first. Windows under 40x14 are left alone.

  | Layout | When |
  |---|---|
  | wide | only when btop gets its 80 columns |
  | tall | btop capped at 30 rows; the rest goes to sessions |
  | compact | from 96 columns; btop parked on one row, where it idles at 0% CPU |
  | narrow | one column |

  The sessions pane gets at least 12 rows. Panes are found by the command they run, never by index or window name.
  Runs are serialised by `~/.claude/dash/layout.lock`.
- **Names with spaces.** Window names containing spaces now work in `dash-theme`, `tmux-sessions-window` and
  `tmux-pin-tab`.

### Sessions panel

- Sessions are sorted busy, then warm, then cold by wake cost.
- A red `×2` marks one conversation running in two windows.
- "… N more · K over 400K hidden" ends the list when it does not fit.
- The legend shows only when rows are free.
- **Cache-expiry nudge.** An idle session past `CTX_WARN_K` with less than `NUDGE_MIN` minutes of warm cache left gets
  one tmux message on every attached client: continue it now, or `/handoff`. `NUDGE_MIN` defaults to 10; 0 turns it
  off.

### Usage panel

- **Removed:** the per-session context block. The sessions panel and the browser show it.
- **Added:**
  - "warm now: N sessions, $/step · next cold in …";
  - this month, its pace, and its share of `MONTH_BUDGET_USD`;
  - today, the last 7 days, and the top session;
  - 7-day bars when the pane is tall.
- **Budget alerts.** One tmux message at 80% of the budget and one at 100%.
- **`claude-session-index --weekly [--week YYYY-Www] [--out FILE]`** writes a weekly summary in Markdown. The file goes
  to `WEEKLY_EXPORT_DIR` when that is set.

### Session browser

- **Keys:**
  - Ctrl-S cycles the sort within blocks: recent, spent, context, wake cost. The choice is remembered.
  - Ctrl-V opens the row's note, or its digest, in a tmux popup.
  - `?` (with an empty filter), Ctrl-/ or F1 lists every key. A hint line shows the keys that fit.
- **Filters.** Words combine with tokens: `is:open is:warm is:cold is:running is:idle is:orphan`, `>400k` / `<100k`
  for context, `block:Exp`, and `$>5` / `$<1` for spend. The search also reads a note's title and its `next:` line.
- **Colours:**
  - bold cyan (the theme's second colour): cache warm;
  - plain: cold;
  - yellow or bright red: context past `CTX_WARN_K` or `CTX_CLEAR_K`;
  - bold white dot: busy right now.
- **Open block.** The oldest note comes first. Each row shows its note's age (`note 3d`), yellow after 7 days.
- **Orphans.** A note whose transcript Claude Code purged still gets a row, marked "transcript gone". Enter there offers
  only `n`.
- **Continuing a thread.** Enter, `n` and `r` first check again whether the session started running elsewhere or was
  already continued, so neither happens twice. When a thread is continued from a note it inherited, the new session's
  prompt names that note and a fresh digest.
- **Park (Ctrl-T)** writes the stub note at once. In the background, `PARK_MODEL` then rewrites it as a real note with
  a title and a `next:` line. The model reads only the digest. The default, `haiku`, takes about 15 s and costs under
  1¢; `off` keeps the stub.
  - A reply that is not a real note is rejected.
  - A note edited in the meantime is never overwritten.
  - Failures go to `~/.claude/dash/park.log`.
- **Digests** now include every prompt you typed in the session, sampled when long (about 8K characters).

### Prices and counting

- **Corrected prices:**
  - Sonnet 5.5 cache reads cost $0.10/MTok, not $0.20.
  - Haiku 5.5 prompts over 100K tokens are now priced at $0.50 / $2.50 / $0.05.
  - Fast mode is priced at 2× on Opus 5.5, Opus 5 and Opus 4.8.
  - Opus 4 and 4.1 are priced at $15 / $75.
- **Money format.** Money is always in dollars, right-aligned: `$.06 $8.0 $25 $1.7k`.
- **Duration format.** Every panel uses one format: `45s 59m 4h05 4d17h 12d`.

### Fixes

- **tmux formats.** `#` is escaped as `##` wherever a folder or title reaches a tmux format: `new-window -c` and the
  new Ctrl-V popup title. A folder or title containing `#(...)` could otherwise run a shell command.
- **Two browsers.** They no longer overwrite each other's collapsed or expanded blocks: `picker.state` is merged
  three ways and written atomically.
- **Enter pressed twice** within 30 s no longer resumes a session twice.
- **Bad input.** A JSON line that is not an object no longer stops a panel.
- **Transcripts.** A transcript that only looked truncated is re-checked before it is read again from the start.
- **Handoff notes.**
  - The status is written atomically, and front matter is added when a note has none.
  - Links are written under a lock.
  - Empty notes are skipped.
- **Windows.** A session maps to a window only when its pane is in that window.
- **SLURM.**
  - A hung ssh no longer freezes the panel. A ControlMaster left dead by the Mac sleeping, for example, now times out
    after 90 s.
  - The panel stops the master only when a second probe also times out. It uses `-O stop`, which keeps your open
    ssh shells to the cluster alive.
  - squeue and sacct back off and report errors separately, and the last good rows stay on screen.
- **Weather.** It redraws on resize through a SIGWINCH pipe instead of inside the signal handler, where a frame could
  land in the middle of another. The clock does the same, and `dash-theme` repaints it.
- **Errors.** A panel error draws one red line, with the traceback in `~/.claude/dash/panels.err`, instead of
  crash-looping through the respawn hook.
- **Config.** Quotes and ` # comments` are allowed in values; a bad number falls back to its default with a warning.
- **`install.sh`.** It no longer warns that the status line is missing when `settings.json` refers to it through
  `~/` or `$HOME`.
- **`tmux-claude-save`** gains `--live --all`.

### Upgrade notes

- **Old cache files.** `~/.claude/dash/spend-index.json` (v1) is read once, to keep transcripts that were purged before
  v2. `~/.claude/dash/visible.json` was replaced by `shared/visible-<server>.json`. Neither is used again, and both
  can be moved to a holding folder.
- **Keeping transcripts.** Claude Code deletes transcripts after `cleanupPeriodDays`, 30 days by default.
  `"cleanupPeriodDays": 365` in `~/.claude/settings.json` keeps them a year; `install.sh` does not set it.
- **New settings** in `~/.config/tmux-dashboard/config`: `NUDGE_MIN`, `MONTH_BUDGET_USD`, `PARK_MODEL` and
  `WEEKLY_EXPORT_DIR`. See `config/dashboard.conf.example`.
- **Known issue, fixed by spend index v3 (above).** The spend index lives in each process that shows spend: the
  sessions panel, the usage panel and the browser, once per dashboard.
  - On 2026-10-22 it took 21.6 MB per process for 23.8k API responses, about 0.9 KB per response.
  - It grows with your history. At the October rate, about 20k responses a month, that is about 240 MB per process
    after a year.
  - Rebuilding the response table took 13 ms.
