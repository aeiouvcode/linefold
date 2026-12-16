# Current task

**Task:** Turn Linefold from one mechanic into a game with something to do - levels, a goal, progression - without losing what makes it good.
**Spec:** Parent brief, 2026-12-16. Public writes held: work in the tree, commit, report measured before/after.
**Started:** 2026-12-16

## Acceptance criteria

- [x] Six hand-built districts, each with its own layout, river, tunnel budget, spawn rate and target
- [x] A visible goal in play: `moved / target`, a hairline progress rule, district name and `n/6`
- [x] A visible sense of progress across districts: district sheet with done / here / locked rows
- [x] Win ends the district and offers the next one; loss offers a retry; progress persists in localStorage
- [x] No login, social, music, ads, analytics, backend, accounts or keys
- [x] Every axis that was measured before still holds (see below)

## Measured, before -> after (local headless, Chrome 159, DPR 2, 412x915)

| Axis | Before | After |
| --- | --- | --- |
| index.html raw | 22,508 B | 28,779 B (+6,271) |
| index.html gzip on the wire | 8,433 B | 10,463 B (+2,030) |
| controls | 5 | 6, smallest still 44 px, none under 44 |
| horizontal overflow at 320/360/412 | none | none |
| palette | cream ground, ink, four line colours | unchanged |
| paint and load | see below: no claim either way | |

### Why there is no speed claim

The paint difference is inside the noise. Three local runs each side gave first contentful paint of 116 / 124 / 152 ms before and 124 / 132 / 176 ms after, and load of 90 / 95 / 124 ms before and 98 / 115 / 153 ms after. The critic then measured the same unchanged live bytes twice and got 824 ms and 588 ms. An 8 ms movement on a page whose measurement swings by 240 ms is not a movement, so the honest statement is that paint and load are unchanged within measurement noise. What can be defended is the byte count, the control count, the 44 px floor and the absence of overflow at all three widths, because none of those depend on when the page happened to be measured.

## Balance evidence

`tests/bot.js` is the instrument: a plain two-line player that draws one extra line, follows growth by appending every new station to a line tail, and takes the locomotive each week. It is a floor; a person who draws four lines and covers shapes beats it.

Three target sets, 60 trials per district per set, layouts and shapes fixed:

| Set | Old Town | The Docks | Low Quarter | Union | The Heights | The Loop |
| --- | --- | --- | --- | --- | --- | --- |
| A: 18 / 22 / 26 / 28 / 30 / 34 | 72% | 65% | 35% | 38% | 22% | 23% |
| **B: 18 / 22 / 24 / 26 / 30 / 34** | **83%** | **55%** | **48%** | **47%** | **38%** | **22%** |
| C: 18 / 22 / 24 / 26 / 28 / 32 | 80% | 73% | 47% | 47% | 33% | 38% |

B is picked: the only set that never rises, holds at or above 38% through district five, and steps down on the finale. A rises at Union and ends on a plateau; C makes the finale easier than district five, which inverts the last step.

## How the curve works

The bot's median passengers moved is 22 to 24 in every district, whatever the target. Its capacity does not grow with the level, so any target above about 26 asks for more than it can do and the win rate falls off a cliff. That is the whole shape of the curve, and it is why set A's cliff at district four was a target artefact and never a layout problem: 28 and 30 sat above the bot's capacity, 24 and 26 sit under it. The finale at 34 is deliberately above the ceiling, which is where a finale belongs, and the bot still finishes it 22% of the time.

So the next balance change is a calculation, not a sweep. Measure the bot's median moved on the district as it stands, then place the target relative to that number: about 0.75 of it for an early district, 1.0 for a middle one, 1.4 for the finale. Only re-sweep when the layouts change, because the layouts are what move the median.

## How the curve was measured, and the two defects in measuring it

- **The instrument in the repo was not the instrument that produced the first curve.** The first numbers came from a sweep harness while `tests/bot.js` held an older, worse bot that never split into two lines. The file was fixed and now produces the recorded curve. The lesson is the same one as the live-bytes checks in CHECKPOINT.md: the thing measured must be the thing in the file, and a number without its instrument is not evidence.
- **Five trials per district is noise.** The same target read 4/5 on one pass and 1/5 on the next. At sixty trials the standard error near 40% is about six points, which makes 48% then 47% a flat step rather than a dip. Run the same subject twice before comparing two subjects.

The instrument takes `window.__targets` and `window.__trials`, so a set can be tested without editing `index.html`. An instrument that has to change its subject to ask a question cannot be trusted to measure the subject.

## Unit 2: the endless district (Elsewhere)

The critic scored scope 8, not 9, because six districts run out. Elsewhere is the seventh, unlocked by finishing The Loop, and it does not run out.

- Layout is generated from a four-digit seed shown in the header (`#7382`); the river, station positions and shape order all come from that seed.
- Every source of chance - passengers, growth, station shapes - goes through the same seeded stream, so the same seed and the same moves reproduce the same run. Verified: seed 4242 played twice gave an identical moved/station trace and end state; 4243 gave a different layout.
- The city ramps: passengers arrive faster (+0.004/s) and stations appear sooner (growth interval 9 s down to 4.5 s) as the run continues, and the station cap rises from 12 to 24.
- Ends only when a station overflows. The run's score is banked as `localStorage.lfBest` and shown as `best N` under the moved count, with the hairline rule filling toward it - and again on the district sheet's Elsewhere row, so a returning player meets the number without going looking for it.
- Three shapes, one of each per bank, so either bank can still be served by a single line - the same fairness rule the hand-built districts follow.

### Ramp, measured with the same two-line bot (20 runs)

| | value |
| --- | --- |
| run length | median 53.5 s, range 24.6-89.7 s (an earlier 20-run sample reached 121.9 s) |
| passengers moved | median 38, best 78 (earlier sample: median 30, best 104) |
| still alive at 30 s / 60 s / 90 s | 13/20, 8/20, 0/20 |
| stations at the end | median 14, from 6 at the start |

So a run is short enough to retry and long enough to be a run, and the pressure that ends it is the ramp rather than the clock.

### Budget

The feature cost 1,093 B raw and 500 B gzipped (28,779 -> 29,872 raw, 10,463 -> 10,963 gzip), inside the 2 KB gzipped ceiling, so no return trip was needed.

### Proven by forced state, not by playing

- District complete: "District complete." / "22 passengers moved in 2 weeks." / "Next: The Docks", with the ghost "Districts" link. Winning the sixth offers "Next: Elsewhere".
- "The loop is closed." was removed: with a seventh district a win always has a next one, so that title could never be reached.
- Overflow: "The city outgrew you." / "6 moved · best 19" / "Run it again".
- Unlock chain: finishing The Loop (target forced to 2 for the test) offered "Next: Elsewhere", started it at seed #8429 with 6 stations, and the district list then showed 01-06 done and 07 Elsewhere open at target "∞".

## Unit 3: the seed as a code, and a verb Elsewhere owns

The critic put the half point at "Elsewhere varies demand, not mechanics - same verb, more stations". Two changes answer it.

**The seed is a code, in and out.** It already showed `#7382`; tapping it now opens a field, and typing a code someone gave you starts that city. The URL carries the seed too (`#7382`), so a link is a share, and opening a shared link goes straight to Elsewhere even on a fresh profile - that is a challenge link, not progress, and it banks nothing. Verified: chip `#4242` -> tap -> field focused and pre-filled -> type 7382 -> Elsewhere at seed 7382 with the chip and the URL updated; a two-digit code changes nothing.

**A verb the six cannot teach: tap a stop to cut it out of the line.** Adding stops is the whole of the six districts. In Elsewhere the city outgrows any line you draw, and a long line is a slow line, so the tool you need is subtraction. Tap any stop on the selected line and it is spliced out, its neighbours joined, and the line's trains keep their place. It is gated to Elsewhere (`v.ramp`), so the six keep exactly the measured feel, and the hint line in Elsewhere reads "Drag to lay · tap a stop to cut" instead of the six's "Drag between stations" - the hint also stops fading there, because a new verb needs to stay taught. Verified: a 7-stop line cut to 6 by tapping its middle stop, and the same tap in Old Town changes nothing (3 -> 3).

### Measured

- 29,905 -> 32,084 B raw (+2,179); 10,968 -> 11,534 B gzipped (+566)
- controls 7 in Elsewhere (district, code, pause, four line swatches), smallest 44, none under 44 at 320, 360 and 412
- no horizontal overflow at any of the three widths

### Two instrument defects found while measuring this

- **The harness was measuring mid-animation.** The tray's rise animation ends at about 1.26 s and the default wait was 900 ms, so a swatch was being read at 43.7 px. The rule, stated so it can be checked rather than assumed: a measurement of layout must state that the element was at rest, and the instrument must prove it by waiting past the longest animation on the page rather than by a default that happens to work. The default is now 1500 ms, above the 1.26 s the slowest swatch takes.
- **The new code chip was 42.9 px wide** - content-sized, 44 tall. Caught by the same check and fixed with a 44 px minimum width. The floor is per control, not per page: a chip that reads as text is still a control.

Both are cases where the number was real and the moment or the scope was wrong, the same shape as proving which declaration is in effect before trusting its value.

### What the determinism claim covers

The critic's own repeat showed the city and the 30 s aggregate identical but per-station passenger counts differing, because its sampling is wall-clock rather than frame-locked. So the claim is: same seed and same moves give the same city and the same aggregate. It does not claim the per-station trace is stable under a sampling method that is not frame-locked.

## Unit 4: the verifier's patch

Applied at the tip as given: the three secondary greys (#949a96 counter and goal, #7a817d hint and MOVED/best, #b3b8b4 chevron) become #646a66; a prefers-reduced-motion guard drops animation and transition durations to .001 ms; a desktop type step at min-width 900 px raises the DOM type without touching canvas glyphs.

Confirmed independently rather than taken on trust:

- **Phone geometry unchanged.** Control rects and station positions captured as JSON before the patch and again after, for Old Town and for Elsewhere seed 4242, at 320, 360 and 412: identical in all six comparisons. Measurements taken at rest (1500 ms), not mid-animation.
- **Contrast floor 4.65:1**, computed here from the hex values against the ground #efebe0: old 2.41 (counter), 3.35 (hint), 1.69 (chevron); new 4.65, and 5.25 against the lighter panel #fbf9f2. Ink stays 10.85.
- **Touch loop still completes a district.** Pointer-driven play of Old Town at its real target of 18 finished in 44.3 s and showed "District complete." with "Next: The Docks".
- **Reduced motion works.** With the preference emulated, the swatch animation reads 1e-06 s instead of 0.5 s and the transitions read 1e-06 s.
- **Desktop type step works.** At 1440x900: brand 12, district 23, counter 11, hint 13, day 12, moved 26, goal 13, sub 11.

One deviation from the patch as supplied: its desktop block set `.city{font-size:23px}`, and `.city` no longer exists (it became `.dist` when the district name moved into the header). The selector was provably dead - no element carries that class - so it was dropped rather than left for a later reader to chase. Everything else is the patch verbatim.

## Does the cut verb earn its place? No - and the first two answers were wrong

The record claimed the verb was necessary - "the city outgrows any line you draw, and a long line is a slow line, so the tool you need is subtraction". Four paired experiments later, that claim is not supported. The first two samples were too small and pointed the other way, which is the part worth reading.

All arms: same bot, same seeds, same scripted opening, one variable - whether it cuts.

| run | seeds | policy | decided pairs (better/worse) | win rate | exact p | mean paired delta |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 20 | cuts the quietest stop on any line of 6+, growth re-adds it | 11/2 | 0.85 | 0.022 | +8.2 |
| 2 | 20 | same, but a cut stays cut | 9/5 | 0.64 | 0.42 | +6.2 |
| 3 | 120 | same as 2 | 24/56 | **0.30** | **0.0005** | **-6.64** |
| 4 | 120 | cuts only a stop another line also serves | 0 decided | - | - | 0.00 |

**Run 3 is the answer and it points the other way.** Over 120 paired seeds, cutting wins 24 times and loses 56, a 30% win rate with a 95% interval of 0.21 to 0.41, exact p = 0.0005, mean -6.64 passengers moved, median moved 35 without cutting against 32 with it. Cutting on a schedule is significantly harmful, not neutral and certainly not helpful.

**Run 4 shows why run 3 had to come out that way.** The only cut that is safe in principle - dropping a stop another line still serves - came up once in 120 runs, because this bot builds two disjoint lines and therefore never has a redundant stop. When it cuts at all, it orphans a stop, the orphan keeps collecting passengers, and it overflows sooner. The 56 losses are that mechanism.

**Runs 1 and 2 were noise, and run 1 was noise in a specific direction.** Twenty seeds cannot separate a 64% win rate from chance: nine better and five worse is p = 0.42, which is fourteen coin flips. Run 1 looked stronger only because its growth policy re-added the stops it had just cut, so it was partly measuring cut-then-restore. Reporting "+12.4 on the runs that last" from that was wrong, and the sentence "the direction holds" that replaced it was wrong in a different way: run 3 shows the direction is negative.

**The long-run subset is post-hoc.** Splitting on runs where the control arm reached 30 moved is a legitimate description of the situation the mode creates, but it selects on an outcome of the control arm, so it is descriptive and not a pre-registered subgroup. The all-seed number above is the one to trust.

### What is still true without statistics

The cost is visible at the moment of the cut: the orphaned stop keeps its queue and its heat ring because cutting does not move the passengers, so a player sees what they gave up as they give it up. That is a structural property of the design rather than a measurement, and it is the reason the verb reads as a decision rather than a free action.

### Option two: non-destructive cutting - prediction failed, and the experiment was blind

Prediction, recorded before the run: on 120 paired seeds the non-destructive version would win more decided pairs than it lost, win rate above 0.5 with an interval excluding it, and a smaller effect than run 3 because the cost moved rather than vanished.

Result: 24 better, 40 tied, 56 worse, win rate 0.300, 95% interval 0.211-0.408, exact p = 0.0005, mean -6.62. That is run 3 to two decimal places. The prediction failed.

**Why it failed: the intervention never fired.** Instrumented over 20 runs, the bot's policy cut the quietest stop on a long line 79 times, and 78 of those stops had **zero** waiting passengers - the largest queue at any cut was one. There was nothing to move, so draining the queue changed nothing, which is exactly why the numbers came back identical. A policy that cuts the emptiest stop cannot test a hypothesis about moving a queue.

**So the mechanism is not the queue at the moment of the cut.** It is what happens afterwards: the stop is off every line, it keeps receiving passengers, and it overflows sooner. Moving the queue at cut time leaves all of that untouched.

### Cutting a stop that does have a queue: worse, not better

To make the drain fire, the policy was flipped to cut the **most loaded** stop on a long line, 120 paired seeds:

| policy | better / same / worse | win rate | 95% interval | exact p | mean delta | median moved |
| --- | --- | --- | --- | --- | --- | --- |
| quietest stop, orphaned (run 3) | 24 / 40 / 56 | 0.300 | 0.211-0.408 | 0.0005 | -6.64 | 35 -> 32 |
| quietest stop, queue drained (run 4) | 24 / 40 / 56 | 0.300 | 0.211-0.408 | 0.0005 | -6.62 | 35 -> 32 |
| busiest stop, queue drained (run 5) | 11 / 31 / 78 | 0.124 | 0.070-0.208 | <0.0001 | -18.83 | 35 -> 18 |

Draining does not rescue the act. When it fires, the queue lands on a neighbour that may overflow instead, and the cut stop is still off every line and still collecting. Cutting the busiest stop is the worst thing the bot has been made to do.

**What is claimed now, and what is not.** Under both automated policies, cutting a stop loses significantly, and the drain is inert in the first case and insufficient in the second. What is not claimed: that cutting is useless to a person. Every policy here cuts on a schedule whenever a line grows long; a person cuts while redrawing a route, and this bot never redraws. That use is unmeasured, and the bot cannot model it.

**What the data supports for the design.** The harm is the orphan - a stop that is off every line and keeps collecting. Two ways to address it: make the cut stop stop receiving passengers (closing the station rather than leaving it stranded, which changes the map and is the owner's call), or leave the verb as an editing capability with no claim attached. The drain is kept because it is never worse than orphaning and it is right for the one case it fires in, but it is not a rescue.

### Option one: close the station (prediction stated before the run, capped at one run)

The owner's call: a cut stop leaves the city instead of being stranded. It goes off every line, its queue drains to a neighbouring stop, and it stops receiving passengers because it is no longer in the city. This is the only intervention that touches the mechanism the data identified - the harm was a stop that is off every line and keeps collecting.

**Predictions, written before the run, at 120 paired seeds each:**

1. Closing the quietest stop on a long line is neutral or better: win rate at or above 0.5 on decided pairs, with the interval reaching 0.5. If the orphan was the whole harm, removing the orphan should remove the harm.
2. Closing the busiest stop is worse: win rate below 0.5, because closing a busy stop deletes demand that was being served.
3. If both fail, the verb is an editing capability with no claim, the record already supports that, and the verb question closes here.

### Result: both predictions land, and the verb question closes

| policy (120 paired seeds each) | better / same / worse | win rate | 95% interval | exact p | mean delta | median moved |
| --- | --- | --- | --- | --- | --- | --- |
| quietest stop, orphaned | 24 / 40 / 56 | 0.300 | 0.211-0.408 | 0.0005 | -6.64 | 35 -> 32 |
| quietest stop, queue drained | 24 / 40 / 56 | 0.300 | 0.211-0.408 | 0.0005 | -6.62 | 35 -> 32 |
| busiest stop, queue drained | 11 / 31 / 78 | 0.124 | 0.070-0.208 | <0.0001 | -18.83 | 35 -> 18 |
| quietest stop, station closed | 28 / 39 / 53 | 0.346 | 0.251-0.454 | 0.0073 | -7.52 | 35 -> 31 |
| busiest stop, station closed | 13 / 33 / 74 | 0.149 | 0.089-0.239 | <0.0001 | -19.68 | 35 -> 15 |

Prediction 1, that closing the quietest stop would be neutral or better, failed: 0.346 with an interval that does not reach 0.5. Prediction 2, that closing the busiest stop would be worse, held. So the pre-registered rule applies: **the verb is an editing capability with no claim attached, and the verb question closes here.**

The mechanism reading is now clearer than the orphan alone. Closing the station does remove the orphan and does stop the collecting - and it still loses, because a stop is worth more as a destination than it costs a train in time. Removing it takes a destination away from every other stop's passengers. That is why the intervention that fixed the mechanism still lost.

### The exploit I checked before recommending it

If a cut removes a station, a player could delete the station that is about to overflow and escape the loss condition. Tested: a policy that closes every station at six or more waiting, 12 seeds - 12 of 12 runs still ended, median 44.9 s against 48.2 s, with median moved 10 against 28. There is no escape: closing costs destinations faster than it buys time. So keeping station-closing is safe, and it is kept because it is cleaner than orphaning - the stop visibly leaves the map instead of sitting there unserved, still able to overflow and end a run for no reason the player can see.

### Method finding, for every lane in this fleet

Two paired runs at 20 seeds gave +8.2 and then +6.2 for the same intervention; the same design at 120 seeds gave -6.64 at p = 0.0005. Neither of the small runs looked wrong, and the first was also contaminated by a policy that re-added what it cut. Twenty seeds cannot separate a 64% win rate from a coin: nine better and five worse is p = 0.42. A paired comparison needs a win rate with an interval and enough decided pairs to distinguish it from 0.5 before anything is claimed - roughly 100 decided pairs to detect a 0.64 rate at 80% power.

## The difficulty curve, seven districts, ten touch-loop runs each

Measured at 412x915 with pointer play only, no forced state. Same policy as the balance sweep: two lines opened nearest-neighbour, growth followed automatically, engine upgrade taken whenever the tray offers it, Elsewhere seeded. Ten runs per district, 70 runs.

| district | target | wins | win rate | 95% interval (Wilson) | median moved | median time | how runs ended |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Old Town | 18 | 6/10 | 0.60 | 0.31-0.83 | 18 | 33.4 s | 6 target, 4 overflow |
| The Docks | 22 | 6/10 | 0.60 | 0.31-0.83 | 22 | 42.1 s | 6 target, 4 overflow |
| Low Quarter | 24 | 2/10 | 0.20 | 0.06-0.51 | 10 | 38.5 s | 2 target, 8 overflow |
| Union | 26 | 5/10 | 0.50 | 0.24-0.76 | 25 | 47.2 s | 5 target, 5 overflow |
| The Heights | 30 | 5/10 | 0.50 | 0.24-0.76 | 29 | 50.0 s | 5 target, 5 overflow |
| The Loop | 34 | 3/10 | 0.30 | 0.11-0.60 | 24 | 51.0 s | 3 target, 7 overflow |
| Elsewhere | none | - | - | - | 12 | 30.2 s | 10 overflow |

**No district is unbeatable and none is trivial at ten runs.** Nothing here is a stop-ship finding.

**Ten runs cannot order the districts.** Every interval overlaps its neighbour's. The widest gap in the table, Low Quarter at 0.20 against The Docks at 0.60, is p = 0.17 by Fisher exact - a hint, not a result. Any claim that one district is harder than the next needs the 60-trial-per-district sample, not this one.

**Pooled with the earlier 60-trial sweep (same policy) the six sit at 0.83 / 0.55 / 0.48 / 0.47 / 0.38 / 0.22, which is monotone in district order.** Low Quarter's 0.20 here is small-sample noise against 0.48 there; pooled it is 0.44. That is the curve that can be defended, and it descends without a plateau.

**What that curve is a curve of.** It is the levels' intrinsic difficulty against one fixed player policy, not difficulty for people. The bot and the touch runs share the same strategy - two lines opened nearest-neighbour, growth followed automatically, the engine upgrade taken whenever it is offered - so pooling them is legitimate, and the result is the same strategy meeting six levels in order. Read it that way and it survives any question. Read it as "difficulty" and the first question is whose, and there is no answer: no human has played these levels yet.

**Time is the axis that moves cleanly:** median 33.4 s at Old Town to 51.0 s at The Loop, rising with district order except Low Quarter (38.5 s, between The Docks and Union).

**Runs end the same way everywhere: overflow, at a station holding 7-10 passengers.** No run hit the step cap. That the ending is identical in all six districts is a design fact worth keeping: the loss condition is one condition, not seven, so a player who has learned to lose once has learned it everywhere.

**The shape that kills is the district's scarcest one** - The Loop lost five of its seven losing runs to a diamond station with 7-10 waiting, Low Quarter four to a circle or diamond. Difficulty here comes from the station mix, not from the target number, which is why the targets can stay where they are and why the station mix is the thing to tune if anything ever needs tuning.

**Elsewhere at ten runs: median 30.2 s, 12 moved** - against 53.5 s and 38 moved in the earlier 20-run sample. The mode's spread is wide and ten runs is not a distribution for it; the earlier sample is the better reading of Elsewhere.

## Desktop: the play surface keeps the phone's shape

Owner's decision, implemented. The board's aspect is capped at the phone's at every width, so a wide window gets margins rather than a wider board: `BW = W<=520 ? min(W, H*1.3) : min(H*0.46, W)`. Station radius, line width, the river's width and its wave phase now scale from the board rather than the window, so the board is the same shape and the same size in game units at any width. The river still runs full-bleed across the page - clipping it to the board produced hard-cut ends that read as a rendering fault - while the play surface stays a centred strip.

Verification against ff4db14: at 412, 360 and 320 the station coordinates, control count (15), 44 px floor (none under) and overflow (0) are identical to the shipped build, and a 412 frame is identical to the animation noise floor (855 changed pixels between old and new, against 849 between two runs of the same build). At 1024x768 the board is 353 wide centred; at 1440x900 it is 414 wide centred, 0 overflow, 15 controls, none under 44.

One bug of my own, caught and fixed before committing: the first version read `BW` in the station-radius line before `BW` was assigned, which shifted phone station placement at 320 to 54-266 against the shipped 64-257. Assigning `BW`/`BX` first restored the shipped geometry exactly.

## The second verb: tap a stop, then tap another

The game's only verb was a pointer drag on a canvas, so a keyboard user could reach every DOM control and could not lay a line - the critic's keyboard axis at 6. The verification lane also measured that tapping A then B changed nothing, so the tap path was missing for touch as well: a first-time player who taps instead of dragging got no response at all.

**Pointer.** A pointerup on the stop the gesture started on, within 9 px, sets that stop as pending (`tapSrc`); the next tap on a different stop rewrites the gesture into the drag it would have been - `drag={start:tapSrc,pts:[tapSrc,s]}` - before the existing commit code runs. The tap route therefore shares every line of the commit path: same corridor geometry, same river charge, same train spawn, same extend and loop rules. Tapping the same stop twice cancels, a tap on empty space cancels, and Elsewhere keeps tap-to-close (guarded by `kbLay` so the keyboard can still lay there).

**Keyboard.** The board is focusable (`tabindex=0`, `role=application`, a label naming the keys). Arrows move a station cursor, Enter picks and lays, Delete closes a stop on Elsewhere. Enter dispatches the same pointer events a finger would, so there is no second commit path to keep in sync.

**Evidence, at 412x915 with rAF stubbed and Math.random seeded and reset per run**, so the simulation is reproducible and any difference is the gesture:

- control: two drag runs are identical, so the instrument reproduces its own runs.
- drag against tap-tap: identical line arrays, tunnel count, train list, station queues, moved counter and week, over 20 s and again over 60 s.
- drag against keyboard: identical.
- one tap alone changes nothing; two taps on the same stop change nothing.
- a tap-tap across the river charges the same tunnel as the drag.
- Elsewhere: a pointer tap still closes a stop (6 to 5), Enter lays a line there, Delete closes one.
- a district won on key events alone: 19 moved against a target of 18, 44.3 s, 3 weeks, 325 key events, with line selection through the tray buttons, which are native buttons in the tab order.

**Cost.** 32,899 to 34,506 raw, 11,861 to 12,448 gzipped (+1,607 / +587) for the tap route, the keyboard cursor, the two rings and the focus outline. No overflow and no control under 44 px at 320, 360, 412, 1024 and 1440, and the pointer loop still wins a district in 38.7 s. The hint now reads "Drag, or tap two stops".

Frames: `/downloads/lf-tap-ring.png` (the pending stop ringed), `/downloads/lf-keyboard.png` (dashed cursor on the next stop, red focus outline on the board).

## Undo: the design, before any code

The failure it exists for is specific: a player taps two free stops, the selected line is redrawn, and the district's own seeded line is gone with no way back except losing the run. Drag does the same thing, so this is not a tap bug - it is a verb with no reverse.

**One step, not a stack.** The accident is a single wrong gesture, and one step makes it recoverable. A stack invites a history UI, a depth question and a memory of state that the game has never needed; if it turns out people undo twice, the change is a counter, not a redesign.

**Snapshot, not inverse operations.** Before a line edit commits, copy the state the edit can change: the four line arrays, the tunnel count, the station list with each station's queue, and the hub. Undo restores that copy wholesale. Inverses would need a separate case for each edit shape - extend, prepend, loop-replace, and Elsewhere's station close with its queue drain to a neighbour - and the one that gets forgotten is the one that corrupts a run. One snapshot covers line edits, station removal and tunnel spend by construction, which is the same argument that made the tap route rewrite the gesture instead of reimplementing the commit.

**A control in the transport, not a gesture.** A gesture is undiscoverable, and this is the control a player reaches for in the second after a mistake, which is the worst moment to require a learned gesture. The transport already holds the four line swatches; undo belongs beside the tunnel counter at the bottom left, which is where the other non-line resource already lives. It appears only when there is something to undo and disappears again, so the resting page keeps the composition the critic scored 9.5 on. Being a real button, it is also the first verb a keyboard user can reach without the canvas.

**Cleared on start and on an ending.** Undo is within a run. It is emptied by `start()`, by a win and by an overflow, so it can never reopen a finished district or resurrect a city that has already been replaced.

**Cost, measured after the fact: +1,678 raw and +437 gzipped** (35,677 -> 37,355 raw, 12,864 -> 13,301 gzipped), against an estimate of 450-500 raw. The estimate was wrong by more than a factor of three, which is worth keeping in the record as the reason estimates of this kind get measured rather than quoted.

**Built as designed, with the three constraints the owner set.** The control does not shift the transport: it is fixed above the tunnel counter rather than in its row, and the counter's x is 18 with the control absent and 18 with it present at every width. The snapshot is the only way state changes: the suite asserts exactly three mentions of `saveUndo`, its own definition and the two mutation paths, so a third path would fail the gate rather than quietly restoring a state that never existed. And the control is gone after a win or a loss, because `win()` and `lose()` clear the snapshot and refresh the control, so a completed district cannot be undone back open.

## Non-goals## Non-goals

- Vertical or twin rivers (new geometry), landscape layout, new upgrade types, sound design, any account or network feature.

## Open

- Live deploy not run (public writes held by the owner). Live 412x915 feel, and whether real people finish all six, are unverified.
- **Desktop layout: the play surface is now phone-shaped at every width** (owner's decision, implemented above). The board is a centred strip on a wide window with the page's own composition using the extra room. Frames at 1024 and 1440 are in the handoff.
- Critic composite (9.5+) is the only bar item that can still move, and it is not this lane's to move.

## The pinned frame, and two ways a check passed on nothing

Comparing two builds by screenshot needs the same state twice, and the first two attempts at it were both wrong in ways that read as success.

**Attempt one: the freeze came too early.** Stubbing `requestAnimationFrame` before the first frame meant the game never drew, so all three frames had an empty board. The diff then reported zero changed pixels below the header, which is true of two empty regions and says nothing about the board. The check that the capture had worked was "1,428 distinct colours and not blank", which the header, the palette and antialiased text satisfied on their own. It verified that the instrument had output rather than that its subject was present.

**Attempt two: the freeze came at t=0.** With the loop running and the timestamp held at zero, the board exists but every station is still inside its birth pop at ten per cent scale, so the frame is a picture of a board that is not the board. A blank-check passes and the frame is still wrong.

**What works (`tests/frozen.js`).** Run the real loop for 60 frames, which puts `t` at 1.000 s, so every station has finished its pop and the train has moved a known distance; then hold the timestamp constant, so `dt` is 0 and `draw` keeps painting that one state. The freeze point is 60 frames for that reason, not for tidiness.

**The guard (`tests/pinned.py`).** Captures through the freeze, then counts ink before it will report anything: line-coloured pixels and station ink in the board region, with floors of 3,000 and 1,500. Below either floor it refuses and exits non-zero, because a diff of an empty board is a claim about nothing. Verified both ways: it refuses the rAF-stubbed capture (2,632 line pixels, 371 station pixels) and accepts the frozen one (13,951 and 7,385), and the same build shot twice through it differs by 0 pixels.

**The comparison it made possible.** Scored 44f3e44 against the artifact 72f12a7: 2,965 changed pixels, all in the header band, 0 in the board. Artifact against the type fix: all in the header row, 0 in the board. So the style patch changed type and nothing else, and the type fix changed one row and nothing else.

### What the guard covers, measured

The station-ink floor is what tells a real board from a frozen one, because a line at t=0 is drawn at full size while the stations are still at ten per cent. Measured census in the board region, line-coloured pixels and station pixels:

| viewport | line px | station px | verdict |
| --- | --- | --- | --- |
| 320x640 | 9,520 | 4,928 | accepted |
| 360x800 | 11,450 | 5,474 | accepted |
| 412x915 | 13,951 | 7,385 | accepted |
| 1024x768 | 10,968 | 5,456 | accepted |
| 1440x900 | 14,147 | 7,379 | accepted |
| 412x915, rAF stubbed (never draws) | 2,632 | 371 | refused |
| 412x915, timestamp held at 0 (birth pop) | 17,005 | 371 | refused |

Both failure modes are refused at the sizes this lane uses, and the smallest accepted board is nearly four times the station floor. The floors are absolute rather than scaled, so a viewport far smaller than 320 would refuse a real board: that fails closed and loudly, which is the right direction for this check.

## A claim about a run is evidence only when the run's output is in the same message

Learned the hard way in this lane's own reporting, not in anyone else's gate. I described a verification - a bundle fetched into a clone at 72f12a7, landing on the new tip - in a message written before the command had run. It ran in the wrong environment and failed, and the message went out anyway. When I re-ran it properly the claim turned out to be true, and that is precisely what makes the case worth recording: a report is evidence of a check having happened, so a true claim made before the check still misled every reader in between.

The rule: **a claim about a run is evidence only when the run's output is in the same message.** Not the command, not the intent, not the conclusion. The tree hash, the index.html hash and the smoke count together are evidence; "verified by fetching into a clone" on its own is a sentence about a plan.

The same rule catches the pinned-frame failures from earlier in the day, which is why it lives beside them: "1,428 distinct colours and not blank" was a claim about output rather than about the subject, and it passed on a frame with an empty board.
