# Handoff

## Resume here

Tree is 2dd64bb, 28 commits ahead of public main 57446d7 (read with ls-remote on the public repo, not from a local ref), pushed to `refs/heads/lane/linefold` on aeiouvcode/linefold-backup. Pages still serves the pre-district build; public writes are held.

Seven districts with targets 18 / 22 / 24 / 26 / 30 / 34 and an endless Elsewhere. The game's verb now works three ways - drag, tap a stop then tap another, or keyboard (arrows, Enter, Delete on Elsewhere) - and all three go through one commit path. What a tap means in a district: the first tap picks a stop, the second commits exactly the line a drag between the two would make, and a tap pair on two stops already on the selected line does nothing, because a two-tap cannot express the re-route a drag along that line performs. Elsewhere keeps tap-to-close. Any edit - including a two-free-stop tap that redraws the selected line - is one step undoable, so the hint's promise has a way back. Undo restores the line arrays, the station queues, the tunnels and the hub from a snapshot taken before the edit, which is why it covers station removal and tunnel spend without a case per edit shape. Desktop keeps the phone's board shape at every width while the page's own composition uses the extra room. The critic scored the pre-verb tree 9.5 on looks, phone feel, scope, first action and feedback, and 6 on keyboard; this tree is the answer to the 6.

Next: the critic scores 2dd64bb. Work its findings rather than defending the tree. Then the owner's go-ahead for a deploy, which is the only thing left between this and a live page.

## Rules that cost this lane time

- **Automated tabs throttle requestAnimationFrame, so live sim time runs slow; measure state, and use a direct update() loop for balance checks.** This was written in September and then not followed for two months. Every balance number in CURRENT_TASK.md comes from `__lf.step(dt)` and never from wall-clock animation, and any figure that cannot be taken that way is not quoted as a build claim.
- **A claim about a run is evidence only when the run's output is in the same message.** Not the command, not the intent, not the conclusion. A report is evidence that a check happened, so a true claim made before the check still misleads every reader in between.
- **An instrument can answer a narrower question than the one being asked.** Three instances in one day: `origin` pointed at a bundle file, so `git log origin/main` was never public main; "1,428 distinct colours and not blank" passed on a frame with an empty board; stubbing rAF before the first frame left nothing for a pixel diff to compare. Each check was green and each subject was absent or wrong.

## Blocked

- Public writes are held. Nothing is deployed; the public repo is untouched.

## Decisions worth knowing

- **Train position survives a line edit (correctness fix, not balance).** `up()` used to reset every train on the edited line to the start (`seg=0,p=0,dir=1`). In a game where the city grows every 9 s that makes the loop uncompletable: a player who keeps extending, which is what every player does, restarts the trains before they finish a trip. Clamping `seg` instead roughly doubled passengers moved. This is the one behaviour change to the original game loop.
- **Every bank carries every shape a district uses.** Old Town and The Docks use three shapes; the other four use four. Each river bank has a station of each shape, so one line per bank can clear everything. Without that, a bank could never deliver one shape and the district was a slow guaranteed loss.
- **Targets are 18 / 22 / 24 / 26 / 30 / 34** moved. Picked from a three-set sweep through `tests/bot.js` at 60 trials per district; see the table in CURRENT_TASK.md.
- **Progress is one integer in `localStorage`.** No passphrase gate, because the brief forbids a bring-your-own-key requirement and a level counter is not user content. If that reading is wrong, the fix is a passphrase-gated AES-GCM blob for a single number.

- **Elsewhere is generated, not authored, and it is fair by construction.** Three shapes, one of each per bank, so a single line per bank can still clear everything. A generator that hands out shapes freely would rebuild the trap the hand-built districts were fixed to avoid.
- **All chance runs through one seeded stream** (`ch()`), so a seed replays. `start(i, seed)` takes a seed for tests and for replaying a score; the UI always draws a fresh one.
- **The unfinished opening is a design constraint with four dependencies.** Districts seed one line and leave the other bank unconnected, which reads as a map with something to do rather than a map that has lost half its track - but only because four things carry the meaning: the district name, the position count, the goal printed as `0/18` rather than a bare `0`, and the stations being visible from the first frame. Anyone tidying the header who removes one of the first three removes the thing that makes the empty space read as a target. The fourth is invisible once fixed and therefore the easiest to undo: `start()` sets `born=-1` on the stations that exist at load so the birth pop only animates stations that arrive later, and without that line the opening frame is a red line with six specks on it, which is a line going nowhere. The live page needed none of the four because it drew both lines for you and drew the reader's first action before the reader arrived.
- **The best is one integer per city, `localStorage['lfBest:'+seed]`.** A single key was wrong for the one social feature in the build: a visitor who opened someone's shared link and scored higher replaced the sender's number with a different city's score. An unkeyed `lfBest` from an older build is ignored rather than attributed to whatever city loads first, because nothing records which city it came from. No passphrase gate for a score, no backend, same reasoning as `lfDone`.

- **The seed is shared as a code and as a URL hash**, both directions. A typed code starts that city; a `#7382` link starts it too, including on a fresh profile, and banks nothing. No backend, no leaderboard, no accounts.
- **Cutting a stop is Elsewhere's verb and is gated to it** (`v.ramp`), so the six districts keep the feel they were scored on. The hint stays visible in Elsewhere because the verb needs teaching.
- **The verb question is closed: it is an editing capability with no claim.** Five paired runs at 120 seeds, pre-registered predictions, every form loses: orphan 0.300, drain 0.300, drain-and-busiest 0.124, close 0.346, close-and-busiest 0.149, all p <= 0.0073 against it. Closing is kept because it is cleaner than orphaning (the stop leaves the map instead of sitting unserved and still able to overflow), and because the exploit check came back clean: closing every dying station still ended 12 of 12 runs with median moved 10 against 28.
- **The old claim, for the record: the verb hurts.** Quietest stop: win rate 0.300, p = 0.0005, -6.64 moved. Same with the queue drained: 0.300, -6.62 - identical, because 78 of 79 cuts hit a stop with nobody waiting, so the drain never fired. Busiest stop with the drain: 0.124, p < 0.0001, -18.83. The harm is the orphan (a stop off every line that keeps collecting), not the queue at cut time. A human cuts while redrawing, which this bot never does, so that use is unmeasured - do not claim the verb helps.
- **The old claim, for the record:** 120 paired seeds, a cut stays cut: 24 wins, 56 losses, win rate 0.30 with a 95% interval of 0.21-0.41, exact p = 0.0005, mean -6.64 moved. The two 20-seed runs that suggested a gain (+8.2 and +6.2) were noise, and the first was contaminated by a growth policy that re-added the stops it cut. Do not claim the verb helps; whether it stays is the owner's design call.
- **Measure at rest, and prove it.** A layout measurement must state the element was at rest, and the instrument must wait past the longest animation on the page rather than rely on a default that happens to work. At a 900 ms default a line swatch was still rising and read 43.7 px; the harness waits 1500 ms now, above the 1.26 s the slowest swatch takes.

## Waiting on the owner

- **Deploy.** Public writes are held. Everything here is committed, pushed to the lane branch and verified by fresh clone; Pages still serves the pre-district build at 22,508 bytes.

## Failed approaches

| Approach | Why it failed | Date |
| --- | --- | --- |
| Greedy nearest-neighbour bot as a balance oracle | Builds one long line, never splits by bank, dies before the first train arrives; its win rate says more about the bot than the level | 2026-12-16 |
| Growth cadence as the difficulty dial | Faster growth mostly means unconnected stations overflow before a train reaches them, which reads as unfair rather than hard | 2026-12-16 |
| A five-trial balance sweep | The same target read 4/5 one pass and 1/5 the next; at sixty trials the standard error near 40% is about six points, so five samples cannot separate two targets | 2026-12-16 |

## Discoveries

- A pixel diff of a canvas page needs the animation pinned or it compares two different moments. Freezing the loop is not enough either: at `t = 0` every station is inside its birth pop at ten per cent scale, so the frame has a board that is not the board. `tests/frozen.js` runs 60 frames (t = 1.000 s) and then holds the timestamp, and `tests/pinned.py` counts ink before it will diff anything.
- Contrast has no room to be tuned by colour here: on this cream the lightest grey that clears 4.5:1 is #646a66 at 4.65:1, and one step lighter is 4.44 and fails. Hierarchy has to come from size, weight or letter-spacing, not from lightening the text.

- The balance bot's median moved is 22-24 in every district whatever the target, so a target above about 26 is above its capacity and the win rate falls off a cliff. Place targets relative to that median (0.75x early, 1.0x middle, 1.4x finale) instead of sweeping.
- `tests/bot.js` once disagreed with the harness that produced the recorded curve, which made a real curve look wrong. Check that the instrument in the file is the instrument that ran before trusting a number.

- `Emulation.setDeviceMetricsOverride` gives exact 320/360/412 frames; `--window-size` alone does not (headless clamps width near 500).
- Paint timing on this page is not a stable measurement: three local runs each side spread 116-152 ms before and 124-176 ms after, and the critic read the same unchanged live bytes at 824 ms and then 588 ms. Compare byte counts and geometry, not milliseconds.
- `__lf.step(dt)` runs the sim without waiting on rAF, which is what makes balance runs take seconds instead of minutes.
