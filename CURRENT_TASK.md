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

## Desktop composition (2026-12-18)

The desktop review failed the page for one reason: the header spanned the full width while the play
surface was a centred strip, so the page had two ideas of how wide it was. The bottom-left tunnel counter
read as debris at that width.

- At min-width 900px the header becomes a centred column of min(640px, 100% - 36px), and the tunnel
  counter and the pause control move to that column's edges instead of the page's.
- The board grows: BW = W<=520 ? min(W,H*1.3) : min(W-72, max(H*0.60, min(H*1.3,340)), 720), which is
  540 at 1440x900 against 414 before.
- The river stays full-bleed; the play surface stays a centred strip inside the column.

Measured at 320, 412 and 1440, before and after: at 320 and 412 every control rect, the header rect, the
tunnel counter and the canvas rect are identical and there is no overflow (scrollWidth = innerWidth);
the only changed width is 1440, which is the point. Frames: /downloads/desk/linefold-branch-1440.png
(before) and /downloads/desk/linefold-branch-fixed-1440.png (after).

## Characterisation: what the ten-seed runs do and do not say (2026-12-18)

This is the section a reader should open before quoting any number about whether a district can be won.

### The instrument, and the one thing that was wrong with it for two hours

The page was never edited. A seeded LCG replaces `Math.random` through CDP's
`Page.addScriptToEvaluateOnNewDocument`, so it is installed before any page script runs and every
draw of the simulation comes from the seed:

    let a = SEED; Math.random = () => { a = (a*1103515245 + 12345) & 2147483647; return a / 2147483647 }

A station counts as captured when it is within **29 px** of the polyline the drag actually drew, in
CSS px, not when the drag was aimed at it. That distinction is the whole difference between measuring
the game and measuring the intent.

Each run returns a digest over the drawn topology, the captured set and the event count, and the guard
was proven able to fail before it was trusted: a deliberately wrong run (aimed at 0-1, drawn through
0-2) returned INVALID. A guard that has only ever been seen green is not a guard.

**The defect: for two hours the harness reported blocked runs as results.** The page pauses itself at
every 22 s week boundary behind an un-dismissed modal, and the harness never dismissed it, so runs
that had stopped at 22 s were being scored as runs that had finished. Every number produced before
that was found is void, which is why the enumeration below starts after it.

### The enumeration: 12 topologies, one seed, cap 60 s, modal answered

| topology | moved of 18 | ended |
| --- | --- | --- |
| two 3-chains (0-1-2, 3-4-5) | **16** | overflow, 31.3 s |
| one 6-line | 11 | overflow |
| 4-row + pair (F) | 8 | overflow |
| the other nine | 0-2 | overflow |

One run per topology cannot rank them: the spread *within* one topology turned out to be the size of
the difference between topologies. That is the finding the table is here to record.

### Ten seeds of the best topology, on the build that ships

Ten seeds, cap 60 s, real touch drags, and the week offer picked through the strip the way a player
would - one click per pending offer. 412x915, branch review/first-run.

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| moved | 14 | **18** | 4 | 12 | **20** | **20** | 1 | 17 | **18** | **19** |
| won | - | yes | - | - | yes | yes | - | - | yes | yes |
| end | 33.6 | 33.4 | 21.8 | 30.5 | 33.4 | 39.0 | 19.5 | 34.3 | 30.9 | 34.4 s |

**5 of 10 reached 18**, wins in 30.9-39.0 s, no run blocked by the offer. Seeds 3 and 7 died at 21.8
and 19.5 s, before the first week boundary, so they took no upgrade - the loss condition, not the offer.

The ten seeds are not the same ten runs as the retired table below. The seed sets the page's random
stream, and that stream diverges as soon as the loop stops being paused, because the pause changed how
many frames ran per second of game time. So this is ten fresh draws, not a paired comparison: 5/10
against 1/10 is Fisher exact p = 0.14 two-sided and the intervals overlap (0.24-0.76 against
0.02-0.40). What it establishes is that the target is reachable on the shipping build and that nothing
in the offer path blocks a run. It does not establish that the offer change made the district easier.

### Ten seeds of the best topology, on the retired build

Same topology, ten seeds, cap 60 s, modal answered:

| seed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| moved | 16 | 11 | 17 | **19** | 4 | 10 | 4 | 17 | 6 | 7 |
| reached 18 | - | - | - | **yes, 32.9 s** | - | - | - | - | - | - |

Scores 4-19, loss times 19.2-44.1 s, **1 of 10 seeds reached the target of 18**.

### What that is, in the words it has to be quoted in

> The target of 18 was attained by a fixed script on 1 of 4 seeds in 32.9 seconds. That is a
> reachability demonstration. It is not a difficulty verdict and it is not "the district is winnable by
> a player". A fixed plan that upgrades at one moment is strictly weaker than a person who reacts to
> the spawn, so 1 in 4 is a floor on human success, not an estimate of it.

The count moved from 1 in 4 to 1 in 10 as seeds were added, and 1 in 10 is the number this lane
carries. Reachability is demonstrated; difficulty is not measured here at all.

### Withdrawn, and why they are written down

- **"13 of 18."** Reported once, never reproduced in any later run of the same topology. Withdrawn.
- **"Loss time is deterministic."** Ten seeds give loss times from 19.2 s to 44.1 s on one topology.
  The claim was wrong, and it was wrong in the direction that flatters an instrument: it made a noisy
  measurement look like a stable one.
- **"Not shown reachable."** Superseded by the ten-seed run above; the target was reached.

### The overflow ring: a ratio ladder, then two rulings

The ring that telegraphs overflow was drawn at `rgba(44,51,49,.12)` on `#efebe0`: **1.23:1** computed
and 1.24-1.25 measured off the pixels. The red heat arc on top of it was the only visible mark, so a
third and two thirds of the limit could only be compared as arc lengths against nothing.

Ladder, computed from the same ink at rising alpha against the cream ground: .30 -> 1.73, .45 -> 2.44,
.60 -> 3.43, .75 -> 5.29, .90 -> 7.75, solid ink -> **10.85:1** measured off the pixels. (An earlier
10.12:1 in this lane's messages was an arithmetic slip; 10.85 is the measured value and supersedes it.)

Solid ink fixed the denominator and broke the hierarchy: at 10.85 the track outshouted the arc, which
is 3.56:1 and cannot be raised to 4.5:1 against both near-black ink and cream ground, because no
colour sits 4.5 from both. The owner's ruling is the resolution, and it is a measurement rather than a
preference: **the arc is louder by weight, not by contrast.** Track `rgba(44,51,49,.6)` at `R*.28`,
arc `#d64b43` at `R*.5`.

| | track | arc |
| --- | --- | --- |
| stroke at 412x915 | 3.46 px | 6.18 px |
| stroke at 320x568 | 2.80 px | 5.00 px |
| contrast on the ground, 412 | 3.51:1 | 3.56:1 |
| contrast on the ground, 320 | 3.54:1 | 3.60:1 |

So the two marks are now almost equal in contrast and separated 1.8:1 in mass. Coverage measured off
the pixels at 412: **33.8%** of the circle at f=0.333 and **67.1%** at f=0.671.

**At 320 the bands stay separate but the fraction can be eaten.** A radial scan at the arc's
mid-angle finds 5.12 px of red and 0 px of track; at the track's mid-angle 2.88 px of track and 0 px of
red. But at a station whose passenger cluster is drawn on the arc's side, the visible red measured 24%
against a true 33.5%, because the cluster sits at 1.85R and the ring band runs 1.8R-2.3R. The
occlusion is not caused by the weight change and predates it; it is recorded here as the one place a
weight-based hierarchy loses the fraction, and the one-number fix (push the cluster outside 2.3R) is
the owner's call.

### Forty sequential runs, one browser at a time

The ten-seed table above was measured with up to six browsers running at once. This game's behaviour is
frame-rate sensitive - the same finding as the seed stream diverging when the loop stops being paused -
so a browser starved by siblings plays a slightly different game. Forty runs were therefore repeated
with one browser at a time, nothing else on the machine:

| | sequential, 40 runs | pooled, 40 runs (up to 6 browsers) |
| --- | --- | --- |
| reached 18 | **29** | 27 |
| rate | **72.5%** | 67.5% |
| 95% interval (Wilson) | **57.2-83.9** | 52.0-79.9 |

The sequential rate sits inside the pooled interval and the pooled rate sits inside the sequential one,
so the concurrency confound did not move the rate at these counts.

Sequential distribution: moved 1 to 20, median 19; wins 33.4-39.0 s with 25 of the 29 inside 33-36 s;
losses 21.1-35.1 s; two runs took no upgrade and both died before the first week boundary, which is the
overflow condition rather than the offer.

**Reachability is the gate and it passes; the rate is a design reading and is the owner's call.** The
policy here never reacts to a spawn, so the rate is a floor for a person rather than an estimate of one.

### The starter line is not a gauge sample

Every district opens with a red line already drawn through its first three stations. That line's own
red lies on the circle a ring reading samples, so a ring measured on a station the line crosses reads
the line as heat: at station 2 with a true fraction of 0.833 the visible red measured 0.892 at 412 and
0.898 at 320, and on the first pass, which sampled stations 0-2, a true 0.167 read 0.379.

**Any station the drawn line crosses is not a valid gauge sample.** Read the ring on stations the line
does not pass through, and say which stations were used. A reader who does not know this will
re-derive the 21-point error at low fractions and conclude the ring broke, when what broke was the
sample. (The same line is why an early 320 ring frame appeared to have a red bar across the station: it
was the starter line, not a stray drag.)

### The probe line

**A probe that cannot reach the condition demonstrates nothing.** Tonight the thing blocking the probe
was the page's own feature: a modal that paused the game at 22 s, and a harness that scored the pause
as a result. The rule that follows is not "check the harness" in general, it is specific: before
believing a null result, prove the probe can produce a positive one, and if it cannot, find out what
stopped it before you write down what it found.

### The first-run fixes this section was measured against

The modal is gone as a block: the week offer is a strip above the tray, it never pauses the game, it
persists across weeks until it is picked, and it counts what is waiting. Measured at 412x915, two
lines drawn, no click after: before, game time stopped at 22.01 s and was still 22.01 s 14.6 s later
with moved frozen at 2; after, game time runs 22.14 s to 31.19 s and moved climbs 1 to 12. Offer
persistence: at week 2 one offer is pending and no count shows; at week 3 two are pending and the strip
reads "2 waiting"; one pick leaves the strip up with one pending; the second pick closes it.

## The design review's four fixes (2026-12-18)

The critic reviewed 882ab29 and found one defect and three gaps. All four are fixed on review/first-run at
fef2852, and each one was measured before and after.

1. **Safe area.** The tray sat at `max(16px, env(safe-area-inset-bottom))`, which is not the same as adding
   the inset: with a 34 px home indicator the swatches' lower edge lands exactly on the indicator line with
   no gap of its own. Now `calc(env(...) + 16px)` - unchanged at 16 px where there is no indicator, 16 px of
   clear space above it where there is. The inset could not be emulated in this Chrome build
   (`Emulation.setSafeAreaInsets` is absent), so this one is checked as a rule plus the unchanged zero-inset
   measurement, not as a device measurement.
2. **The gesture stays at every width.** At 360 and below the gesture line was the one being dropped to make
   room. Now the goal shortens - "18 passengers before a stop overflows" - and the gesture stays. The frame
   caught what no measurement had: at 320 the sentence ran under the pause button at x 266, so the hint takes
   a 46 px right padding there and the text ends at 256.
3. **Desktop earns the width.** Column 640 -> 960, counter and pause anchored to it, and a real type step:
   brand 13 -> 16, hint 13 -> 16 (gesture 14), day 13 -> 15, counter 26 -> 36, district 23 -> 28, sub 13 ->
   15. The board goes 540 -> 648 at 1440x900 and 461 -> 553 at 1024x768, from the height factor 0.60 -> 0.72.
   No horizontal overflow at 320, 390, 412, 1024 or 1440.
4. **The tunnel counter has its unit.** "2 left" -> "2 tunnels left", moved above the tray so the words fit,
   and anchored 12 px left of the tray at desktop rather than stranded at the column edge.

What the review said to leave alone and was left alone: the palette, the route's weight and soft shadow, the
river band, the stop geometry, the letterspaced masthead and the centred composition.

## Deployed, and the repo that publishes (2026-12-18)

The lane had been committing to `aeiouvcode/linefold-backup`, which publishes nothing. The live page is served
from `aeiouvcode/linefold`, branch `main`, root - a different repo with an unrelated history. The work is now on
both: linefold main carries it and Pages serves it.

Deploy trail, each read back from the origin with a cache-busting parameter rather than assumed:
`312e410` -> `50ce6d8` (index.html 9fc94b6b, 38,148 bytes) -> `214e2a8` (index.html eaf5029a, 38,124 bytes,
the frame-ancestors removal) -> the gesture fix. Verified in a browser after the push, not by hash alone: the
page renders, `__lf` exists, a drag lays a line, and `__lf.step(1/60)` moves the counter 0 to 6.

Three things worth keeping:
- **A byte hash proves the file arrived, not that the page runs.** The page carries a CSP with script and style
  pins; a wrong pin gives a blank page that hashes perfectly. Load it and read the console.
- **Three of the copy strings are not in the source.** The goal is composed at runtime from the level target and
  "TUNNELS" is uppercased by CSS, so grepping the bytes for them finds nothing. Read the DOM.
- `frame-ancestors` cannot be delivered from a `<meta>` tag; the browser logs it as ignored on every load. It was
  removed rather than left as noise our own CSP created.

## Every district is winnable, and the solver is now a test (2026-12-18)

Six districts, six wins by a bot that plays the real game. `tests/solve.py` is that bot and
`tests/solver-baseline.json` pins the results; a district that stops winning inside its
attempt budget is a level defect, and nothing else in the repo can detect one.

The mechanic, as three strategies found it: joining same-shape stations in pairs won nothing;
running a line through every station of a shape won five; two long lines crossing the shape
groups - so a passenger can change lines at a shared stop - won the sixth, The Loop, on its
seventh attempt.

The par's constant was 2.5, taken from the single Old Town win. The six wins give ratios of
2.75, 2.63, 3.37, 2.89, 2.98 and 2.29 - median 2.82 - so the constant is now the median and
the par is 325 s rather than 288 s. The solver is slower than a person, so those are upper
bounds; the provisional word stays on the card until a real week sets it.

One correction worth keeping: an earlier reading said every measured ratio sat above 2.5.
That was true of the five districts won at the time and false once The Loop won at 2.29. The
old par was hard rather than broken.
