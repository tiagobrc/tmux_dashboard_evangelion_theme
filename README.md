# tmux-dashboard

A tmux dashboard for a Mac that runs many Claude Code sessions.

- **`dash`** (window 0) has nine panes. They show the running sessions and what they cost, plus the SLURM queue, local
  jobs and the machine's load.
- **`sessions`** (window 1) lists every Claude session, so you can resume one or continue its thread in a fresh session.
- **Save / restore** brings the Claude windows back after a reboot.

![The dash window](docs/img/dashboard.png)

It was built on one Mac with one SLURM cluster. Everything machine-specific lives in
`~/.config/tmux-dashboard/config`.

- How it works inside: [docs/how-it-works.md](docs/how-it-works.md).
- What changed: [NEWS.md](NEWS.md).
- The screenshots come from a sandbox with made-up data: `demo/make-screenshots`.

## Install

Requirements:

- macOS on Apple Silicon (for `macmon`), Homebrew, Python 3.11+ and tmux.
- Claude Code, for the Claude panes.
- For the SLURM pane, an ssh alias that logs in without a password.

```
git clone https://github.com/tiagobrc/tmux_dashboard_evangelion_theme.git ~/tmux-dashboard
cd ~/tmux-dashboard
./install.sh --check                      # report what is missing, change nothing
./install.sh --brew --theme magi          # install deps, link everything, apply the MAGI theme
$EDITOR ~/.config/tmux-dashboard/config   # SLURM host and user, weather location
tmux new -s main                          # the dash window is added; prefix+g jumps to it
```

`./install.sh` with no flags:

- links `bin/*` into `~/.local/bin` (put it on your `PATH`) and `config/tmux.conf` to `~/.tmux.conf`;
- links the `/handoff` skill into `~/.claude/skills/handoff/`;
- creates `~/.config/tmux-dashboard/config`;
- sets `statusLine` in `~/.claude/settings.json` if none is set, after backing the file up.

It is safe to re-run. It never overwrites a regular file; an existing one is moved to `<name>.bak-<date>`.

| Flag | Does |
|---|---|
| `--brew` | installs tmux, btop, macmon and python from the `Brewfile` |
| `--theme magi\|eva01\|eva02` | fetches the MAGI theme and applies it (see [Themes](#themes)) |
| `--launchd` | installs and starts `dash-web`, the web mirror for the lock screen, at `http://127.0.0.1:8765/` |
| `--check` | dry run |

**Updating.** Run `git pull`; the scripts are symlinks. When new scripts arrive, re-run `./install.sh`, then
`tmux source-file ~/.tmux.conf`.

**Keep your transcripts.** By default Claude Code deletes transcripts after 30 days. A session without its transcript
can no longer be resumed or restored; its spend still counts if the dashboard had read it before. Set
`"cleanupPeriodDays": 365` in `~/.claude/settings.json` to keep a year. `install.sh` leaves this setting alone.

## Keys

| Key | Does |
|---|---|
| `prefix a` | the next Claude session that needs you, in any tmux session; again for the one after |
| `prefix O` | a menu of the tabs that did not fit ("+N older"); clicking "+N older" opens it too |
| `prefix g` | the dashboard (window 0); recreated if you closed it |
| `prefix S` | the session browser (window 1); recreated if you closed it |
| `prefix T` | pin or unpin the current tab |
| `prefix R` | close the gaps in the window numbers |
| `prefix i` | let the pane under the cursor take keys, or stop it (dashboard panes ignore them) |

## Which session needs you

A Claude Code hook (`claude-state-hook`, added to `~/.claude/settings.json` by `install.sh`, beside any hooks already
there) marks each session's tmux window:

| Mark | Means | Goes away |
|---|---|---|
| `▲` red | waiting for a permission prompt or a question | when you answer it |
| `✘` red | the turn ended in an API error | when you look at the window |
| `●` accent | finished, and you have not looked yet | when you look at the window |

- **Tabs** carry the mark before the window number. The number itself turns yellow past `CTX_WARN_K` and red past
  `CTX_CLEAR_K`.
- **status-right** lists every window that needs you, in every tmux session, as `▲1:3 ✘0:2 ●1:7`: permission prompts
  first, then errors, then finished turns. So a tab that has scrolled away, or lives in the other tmux session, still
  shows.
- **`prefix a`** jumps there in the same order, oldest first, and says what it found.
- **The sessions pane** lists those sessions first, with the mark in place of the dot, and counts them in its title.
- A session finishing in the window you are looking at is marked seen at once. Sessions started before the hook was
  installed are marked from their next turn on.

## The dashboard

| Pane | Shows |
|---|---|
| sessions | the running Claude sessions: context, cost per step, warm cache, spend |
| usage | rate limits, spend at API prices, the size of the spend index |
| slurm | your queue on the cluster and the last 24 h of jobs |
| local jobs | jobs Claude sessions started on this Mac, and the ones that ended in the last 24 h |
| MAGI system | the machine: compute, memory and storage, and who is using it (see below); `DASH_SYSTEM=btop` puts btop back |
| sensors | power and temperatures |
| clock | the time |
| weather | the forecast from Open-Meteo |
| spotify | what is playing; space, `n`, `p`, `+` and `-` work when the pane is focused |

- **Fits the window.** On every resize the dashboard picks a layout that fits: wide, tall, compact or narrow.
- **Fits the content.** The SLURM and local-jobs row shrinks to what they list (4 to 12 rows) and gives the rest to the
  MAGI pane; a need that holds for 20 s re-fits the dashboard, so panes do not jump with every job.
- **The wheel does nothing on the dashboard and the session browser.** It used to scroll a pane back into its old
  frames.
- **Hidden means idle.** The panels and the session browser pause while no tmux client shows them, and catch up
  within ~4 s when you look. The nudge and the budget message still come.
- **Stray keys do nothing.** A key cannot quit btop or pause Spotify. Use `prefix i` to type into one pane.
- **The wheel never changes tabs.** Over the status bar it does nothing; tabs change by click.
- **Errors stay contained.** A pane that dies is restarted. A panel error shows one red line; the traceback goes to
  `~/.claude/dash/panels.err`.
- Every new tmux session gets a dash window, unless `TMUX_NO_AUTODASH=1`.
- Money is always in dollars, right-aligned: `$.06 $8.0 $25 $1.7k`.

### Sessions pane

| Column | Meaning |
|---|---|
| `w19` | the window; `0:w19` when it is in another tmux session. A red `×2` means one conversation runs in two windows |
| `●` | bold white: busy; green: idle |
| title | the session's title |
| ctx | the context, in tokens, that every step (each prompt and each tool call) re-sends |
| step | what one more step costs |
| warm | minutes the cache stays warm (bold cyan), or `↻$14`: what the first step costs once it is cold |
| spent | what the session has cost so far |
| used | time since you last used it |

- Busy sessions come first, then warm ones (least time left first), then cold ones (costliest to wake first).
- When the list does not fit, it ends in `… N more · K over 400K hidden`.
- **Open threads.** Rows the list leaves free show your open `/handoff` notes, newest first, each with its `next:` line.
- **Nudge.** When an idle session past `CTX_WARN_K` has under `NUDGE_MIN` minutes of warm cache left, a tmux message
  tells you once: continue it now, or `/handoff`. It comes even while the dashboard is hidden.

### Usage pane

- **Limits.** The 5-hour and 7-day rate limits, as `/usage` shows them. `claude-statusline` feeds them, so the status
  line must be set up. Every session reports the limits it saw on its last response, so when they disagree the pane
  takes the reading taken most recently, not the highest one - a free reset empties a window without moving its reset
  time, and then the highest reading is the stale one.
- **Spend.** What the transcripts would cost at API list prices: this month, its pace, last month, today, the last 7
  days and today's costliest session.
- **Pace.** Where the month ends if the spending of the last `PACE_WINDOW_DAYS` days (7) carries on: month to date plus
  that daily rate times the days left, today counted only for the part of it that has gone. So it comes down as soon as
  you stop, and a whole idle window brings it to the month to date. `PACE_WINDOW_DAYS=0` uses the whole-month average,
  which a burst raises at once but idling lowers by only 1/days-gone a day.
- **Budget.** With `MONTH_BUDGET_USD` set, the month shows its share of the budget. The pace turns yellow at 80% of it
  and red at 100%. A tmux message comes once when the month to date passes 80%, and once at 100%.
- **Warm now.** How many sessions have a warm cache, what one more step of all of them costs, and when the next one
  goes cold.
- **Spend index.** The memory that counting spend takes in each process that shows spend (both panels and the browser,
  per dashboard), and the size of its file.
- **Spend by month.** In a tall pane, bars in the theme's colour fill the rows down to the clock:
  - one bar per month, with its total above it;
  - this month is solid up to today and faded up to its pace;
  - a set budget is a red dotted line.
- **Where it went.** Rows left under the month chart split this month's spend by model, project and session.
- A short pane keeps the most important lines. With 7 rows to spare it adds the month bars, and with 9 more the last
  7 days.

In a tall window the usage pane has room for every line:

<img src="docs/img/dashboard-narrow.png" alt="The dash window in a tall layout" width="560">

### MAGI system pane

Three units, each with a verdict that answers "may I start another job?": 承認 NOMINAL, 警告 CAUTION, 否決 CRITICAL.

| Unit | Shows | Goes to CAUTION when |
|---|---|---|
| MELCHIOR·1 | busy cores of all, a strip per die (E and P cores), the last 5 min, GPU, die temperature, fan, power | ¾ of the cores are busy, load passes the core count, the die reaches 85°C or the fan 70% |
| BALTHASAR·2 | memory used / cache / free, pressure, swap, disk read / write, every volume, the network while it moves | memory pressure, under 15% available, swapping, a watched volume under 5% or 100G, or all volumes together under 5% |
| CASPER·3 | what makes the machine busy: jobs by Claude window, the Claude sessions themselves, other apps, the SentinelOne agent, the rest of macOS | an app uses more than 4 cores, or one job more than half the memory |

- **The consensus in the status bar**, at the right end of every window: `MAGI 承認` while all three agree; the worst
  unit and why otherwise (`MAGI BAL 警告 memory pressure`); `◇ MAGI 不明` in blue when no verdict came for 3 minutes (no
  dashboard running). Click it for the dashboard. Hidden, the panel stops drawing but keeps judging, so the bar stays
  true while you work elsewhere.
- Portrait: two units side by side over CASPER. Landscape (140 columns and more): MELCHIOR over BALTHASAR, CASPER
  beside them at full height. Spare rows
  make the 10-minute charts taller; the charts survive a restart.
- Load is drawn in the theme's colours, never red: a busy machine is a working one. Only a verdict changes colour, after
  3 samples in a row (15 to clear), so nothing flickers.
- Every volume shows its own `◀` when low. Only `MAGI_WATCH_VOLUMES` (default `Data`) moves the verdict by itself, so a
  mirror disk that is always full does not hold BALTHASAR in CAUTION.
- GPU, temperature, fan and power come from the sensors pane's macmon; there is no second macmon.
- **SentinelOne**, where it is installed: its processes hide their CPU and memory from everyone but root, so CASPER
  reads its log instead - checks in the last minute (mostly code-signature checks of programs as they start), files
  it fingerprinted and the folder most were in, and "scanning" from 300 files a minute. The log stream runs only while
  the panel is on screen (~0.4% of a core). Its CPU stays inside "macOS, SentinelOne and everything else".
- Where the layout has no room it is a 1- or 3-line strip. It costs about as much as btop (~0.6% of one core).

### Local jobs pane

- Columns: `win cpu mem age job`. CPU turns yellow from 50% and red from 400%.
- Keys, after `prefix i`: `s` sorts by age, cpu, mem or session; `f` filters (all, active, long, busy sessions, done);
  `r` resets.
- Finished jobs stay for 24 h. They show when they ended and how long they ran, **but not whether they worked**: a
  job's exit code cannot be seen from outside it.

### SLURM pane

- `squeue` runs every 60 s and `sacct` (the last 24 h) every 5 min, once for all dashboards.
- When ssh or one of the two fails, the pane keeps its last good rows, shows the error, and retries that one after
  30 s.

## Session browser (window 1)

![The session browser](docs/img/session-browser.png)

Every Claude session on this Mac, grouped into blocks, with what it would cost to resume. Each row shows the window
and busy dot, when it was last used and created, its id, context, cost per step, warm minutes or wake cost, spend,
title, note age and folder.

| Key | Does |
|---|---|
| type | filter; a search opens every block |
| Enter | resume the session in a new window in its folder, or jump to it if it is running |
| Tab | show all, idle or running sessions |
| Left / Right | previous / next block |
| Enter on a header | fold or unfold the block |
| Ctrl-G | a flat list, without blocks |
| Ctrl-S | sort within blocks: recent, spent, context, wake cost |
| Ctrl-V | view the row's note or digest |
| Ctrl-T | park the thread (see [Threads](#threads)) |
| Ctrl-X | mark the thread done, or reopen it |
| Ctrl-K | end a running session; it asks first |
| Ctrl-Y | copy `claude --resume <id>` |
| Ctrl-O | show stubs: continued and empty sessions |
| Esc / Ctrl-U | clear the filter |
| `?` (filter empty), Ctrl-/, F1 | list every key |

- Ctrl-K ends the session only on `y`, or `Y` if it is busy. Any other key, or 8 s, cancels. The transcript is kept.
- The browser has no quit key, and ignores the mouse and Ctrl-C/Z/D. If it dies, the `pane-died` hook restarts it.

**The context column.**

- `312K $.06 42m`: each step re-sends 312K tokens for 6¢, and the cache stays warm for 42 more minutes.
- `312K $.06 ↻$2.5`: the cache is cold, so the first step after resuming costs $2.50.

| Colour | Means |
|---|---|
| bold cyan | cache warm |
| plain | cache cold |
| yellow | past `CTX_WARN_K` (200K): /compact soon |
| bright red | past `CTX_CLEAR_K` (400K): /clear or /compact now; for an idle session, a fresh one from a note is cheaper |
| dot: bold white / green | busy / idle |

**Filters.** Words combine with these tokens. The search also reads a note's title and its `next:` line.

| Token | Keeps |
|---|---|
| `is:open` `is:warm` `is:cold` `is:running` `is:idle` `is:orphan` | sessions in that state |
| `>400k` `<100k` | context above or below |
| `$>5` `$<1` | spend above or below |
| `block:Exp` | blocks whose name starts with it |

**Blocks.**

- A session's block comes from the experiment code in its folder or title: `Exp011530` goes to Exp, `Gen022830` to
  Gen, and likewise `Cyt…` and `Seq…`. Other prefixes work too; `SESSION_CODES` sets how they are spelled.
- The order is Open, then Gen, Cyt, Seq and Exp (`SESSION_BLOCK_ORDER`), other codes by recent use, Other, `~`, and
  Auto last.
- Sessions started in `~` without an experiment code are split by topic, such as `~ Lab work`. The rules live in
  `~/.config/tmux-dashboard/topics`; `claude-session-index --print-topics` gives a starting file.
- **Auto** holds the sessions you did not start by hand: `claude -p` and SDK runs, and anything under
  `~/.claude/tests`.

**In a shell.** `claude-session-index` prints the same table, filtered by any words you give it:
`claude-session-index pcr --idle`. Other options include `--json`, `--block Exp` and `--weekly`.

## Wake-cost gate

A prompt to a session whose cache has gone cold, when waking it would cost at least `WAKE_GATE_USD` ($2), is held back
once (`claude-wake-gate`, a `UserPromptSubmit` hook that `install.sh` adds):

```
↻ Waking this session re-sends 644K tokens: $13, then $.16 a step.
  Send it again to wake it - your prompt is in the tmux buffer (prefix ]).
  Cheaper, a fresh session from its note or a digest - it gets your prompt too:
    /exit, then:  claude-continue 5fd8f014
```

- Sending it again wakes the session; the gate holds only the first prompt of each cold spell.
- **`claude-continue <id>`** (paste it after `/exit`, in the same pane) is the session browser's Enter then `n` as one
  command: a fresh session on the thread's note, or a digest made without an API call, in the old session's folder and
  on its model, linked so the old one folds under it. The prompt the gate held (kept for an hour) follows as your
  request. It refuses a session still running and one already continued.
- Slash commands pass, and so does anything it cannot price. `WAKE_GATE_USD=0` turns it off.

## Threads

Close a session without losing its task.

1. **`/handoff`** in a session writes a note to `~/.claude/handoffs/<session>.md`. The note has a title, a `next:` line
   (the single next action), and the goal, state, decisions, dead ends, next steps and files.
2. While the note is open, its session sits in the browser's **Open** block at the top, whatever its folder. The
   preview shows the `next:` line. The row shows the note's age (`note 3d`), yellow after 7 days; the oldest note
   comes first.
3. **Enter** on an idle session that has a note, or on a cold one past `CTX_WARN_K`, asks how to continue:
   - `n` starts a fresh session in the same folder, on the same model, from the note. With no note, it starts from a
     digest of the transcript;
   - `r` resumes the session as it is, and shows what waking it costs.
4. **Ctrl-T parks** a cold session without waking it. A stub note appears at once, then `PARK_MODEL` (haiku: ~15 s,
   under 1¢) rewrites it from a digest.
5. **`/handoff done`** or **Ctrl-X** closes the thread. Ctrl-X again reopens it.

- The old session folds under the new one; Ctrl-O shows it.
- When Claude Code purges a transcript, its open note stays, marked "transcript gone"; there Enter offers only `n`.

## Save and restore

- `tmux-claude-save` writes `~/.tmux-claude-restore.sh`, which reopens each window with `claude --resume <id>` in its
  folder. Dated copies go to `~/.tmux-claude-saves/`.
- `tmux-claude-save NAME` saves a named snapshot that restores into a tmux session called NAME. `--list` shows every
  snapshot, its age, and which of its sessions are gone.
- The restore script skips any session that is already running elsewhere or whose transcript is gone, and lists them
  at the end.
- Saving is manual, on purpose. **Do not run a snapshot saved before 2026-10-21 against live sessions:** it lacks this
  check and would resume them twice.

## Tabs and window numbers

- **Most recent work first.** After the pinned tabs, the tab strip runs from the window you last worked in to the one
  you worked in longest ago: your last prompt or Claude's last finished turn there (`@work_at`, stamped by
  `claude-state-hook`). A new window counts as just used. Window numbers never change, so `prefix <number>` still goes
  where it went; only the drawing order follows the work.
- **Hot tabs keep their place.** A tab worked in during the last 15 minutes (red) keeps the place it took when it
  turned hot: a turn ending in the background, or another prompt, does not move it among the other hot ones. It
  falls back into the order by last work once it has been quiet for 15 minutes.
- **Age shows in the colour and the length.** Green bold while a finished turn waits for you to look; otherwise red bold under 15 minutes, then greys fading at 1 hour and 1 day. Titles get 18
  characters under an hour, 12 under a day, 8 beyond, so more tabs fit.
- **"+N older".** The tabs that do not fit the narrowest terminal showing the session - space alone decides, not
  age. The current tab is drawn with its whole title and counted so, and the strip is refitted on every window
  switch: a short current tab lets more of the older ones out. Click it, or `prefix O`, for a
  menu of them, most recent first. The current window is always drawn, and not counted in N when it is one of them.
  The room left for status-right is what it takes right now (measured), not a fixed allowance.
- `tmux-tabs` writes the order; tmux redraws everything else live. `tmux-tabs --print` shows it.

- **Pinned tabs** stay at the left of the status bar and never scroll away. `dash` and `sessions` are pinned by their
  launchers; `tmux-pin-tab toggle|on|off|list|defaults` handles the rest.
- **`tmux-claude-renumber`** (`prefix R`) closes the gaps in the window numbers. It keeps `dash` at 0 and `sessions` at 1,
  and moves windows without restarting them. `-n` previews.

## Themes

- `dash-theme magi|eva01|eva02|default` switches tmux, btop, iTerm and VS Code together.
- MAGI turns the whole dashboard orange; Claude's own windows keep their colours.
- EVA-01 and EVA-02 colour btop, the clock, the status bar and the terminal, and leave panel text plain.
- `default` goes back to tmux's green status bar, btop's own colours and your terminal's palette.
- The themes need the MAGI-theme files, which `install.sh --theme` fetches.

<table>
<tr>
<td><img src="docs/img/dashboard.png" alt="MAGI theme" width="420"><br>MAGI</td>
<td><img src="docs/img/theme-eva01.png" alt="EVA-01 theme" width="420"><br>EVA-01</td>
</tr>
<tr>
<td><img src="docs/img/theme-eva02.png" alt="EVA-02 theme" width="420"><br>EVA-02</td>
<td><img src="docs/img/theme-default.png" alt="default look" width="420"><br>default</td>
</tr>
</table>

## Settings

Settings go in `~/.config/tmux-dashboard/config` as `KEY=VALUE` lines. The template is
`config/dashboard.conf.example`. An environment variable of the same name wins.

| Key | Default | Meaning |
|---|---|---|
| `SLURM_HOST`, `SLURM_USER` | empty | ssh alias of the cluster's login node, and your user there; when empty, the pane says it is not configured |
| `WEATHER_LAT`, `WEATHER_LON`, `WEATHER_PLACE`, `WEATHER_TZ` | NYC, `auto` | where the weather is for; `WEATHER_TZ=auto` takes the time zone from the coordinates |
| `CTX_WARN_K`, `CTX_CLEAR_K` | 200, 400 | context, in thousands of tokens, that turns yellow or red |
| `NUDGE_MIN` | 10 | warm minutes left that trigger the nudge; 0 turns it off |
| `MONTH_BUDGET_USD` | empty | monthly budget at API prices |
| `PACE_WINDOW_DAYS` | 7 | days of spend the month's projection extrapolates from; 0 = whole-month average |
| `SESSION_CODES` | empty | experiment-code prefixes beyond Exp, Gen, Cyt and Seq, spelled as they should appear (`TC,LM`) |
| `WAKE_GATE_USD` | 2 | wake cost from which a prompt to a cold session is held back once; 0 = off |
| `PARK_MODEL` | haiku | the model that writes a parked thread's note; `off` keeps the stub |
| `WEEKLY_EXPORT_DIR` | empty | where `claude-session-index --weekly` writes `Claude week <YYYY-Www>.md`; empty prints it |
| `SESSION_BLOCK_ORDER` | Gen,Cyt,Seq,Exp | the browser's block order |
| `DASH_SYSTEM` | magi | the dashboard's system pane: `magi` or `btop` |
| `MAGI_WATCH_VOLUMES` | Data | volumes whose own free space can turn BALTHASAR to CAUTION |

## Optional pieces

- **Temperatures.** Put the [iSMC](https://github.com/dkorunic/iSMC) release binary at `~/.local/bin/ismc`. Without it
  the sensors pane shows `macmon` data only.
- **Spotify.** The pane needs the Spotify desktop app; without it, the pane stays idle.
- **Screensaver** (`saver/`): on hold, and not installed (see below).

## Known issues

- **The screensaver goes black** after showing the dashboard for a few seconds. It is on hold; the leading guess is in
  [docs/how-it-works.md](docs/how-it-works.md#screensaver).

## Repository

| Folder | Holds |
|---|---|
| `bin/` | the scripts, linked into `~/.local/bin` |
| `config/` | `tmux.conf` and the settings template |
| `claude/skills/` | the `/handoff` skill |
| `launchd/` | `dash-web.plist.in`, the web mirror's launch agent; `install.sh` fills in the paths |
| `demo/` | the sandbox that makes the screenshots |
| `docs/` | how it works, and the screenshots |
| `saver/` | the "Tmux Dashboard" screensaver, a WKWebView of `dash-web` (on hold) |

## License

MIT, see [LICENSE](LICENSE). The MAGI colours come from [SinsuSquid/MAGI-theme](https://github.com/SinsuSquid/MAGI-theme)
(also MIT), which `install.sh --theme` clones; it is not part of this repository.
