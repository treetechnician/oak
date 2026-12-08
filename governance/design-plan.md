# Governance Console and Star Trek Command: design plan

*Draft 3, tentatively approved 7 December 2026. Stage 1 complete 7 December 2026 (stage1/stage1-report.pdf); building starts with stage 2. Draft 3 runs the loop through the existing audit trail system: the AI Review Summarizer keeps the job it has today, and its output is what the reconciler checks against the Starfleet orders.*

Real-time change control: an approved change reaches the lab system within seconds, and the operator acknowledges it. Game Input Trail records every decision, the existing AI Review Summarizer reviews the record as play goes on, and the reconciler compares that review with the active orders. Rules propose the severity, and a person confirms each finding.

## The lab analogue

| In a lab | In this prototype |
| --- | --- |
| Central change control system | **Governance Console**, on the Windows laptop |
| Lab system | Star Trek: Voyager - Across the Unknown, on the Linux PC (POPOS1) |
| The system's module in the change control system | **Star Trek Command** |
| Approved change | A **Starfleet order**, numbered CC-2026-001 and up |
| Change requester | Data Owner |
| Change approver (QA) | **Quality**, a new role, shown in Star Trek Command as Starfleet Command |
| Operator | The captain (the player) |
| Audit trail | Game Input Trail's recorded decisions |
| Audit trail review | The **AI Review Summarizer**'s review, made the way it is today |
| The review checked against approved changes | The **reconciler** |
| Deviation | A broken order |
| Deviation classification | Severity: the table proposes, Quality confirms |

The console stays generic: it lists lab systems, and today there is one. Choosing it opens the Star Trek Command module, which uses Starfleet's words for the same controls.

## How it works

1. **Request.** A Data Owner writes an order in the Governance Console: the lab system, the order type, its parameters, the reason, a risk class (High, Medium or Low) and an end date or "until rescinded". They sign it.
2. **Approve.** A Quality approver reads it and signs Approved or Rejected, with a reason. Nobody approves their own request, anyone in both groups may do neither, and System Administrators may do neither.
3. **Transmit.** On approval the order is recorded on Linux and shown on the **Starfleet Command panel** within seconds, with a desktop notification: "Captain, Starfleet Command orders: …".
4. **Acknowledge.** The captain acknowledges the order on the panel. The order applies from that moment, and the acknowledgment is recorded. Game Access Control won't start the game while an order waits for acknowledgment, and an order that arrives during play and goes unacknowledged for 10 minutes is a Minor finding of its own, so ignoring the panel can't sidestep an order.
5. **Record.** Game Input Trail records each decision, as it does today.
6. **Review.** The AI Review Summarizer reviews the record as play goes on, one short window at a time. As today, the script computes the facts, the model words them with citations, and the script checks every citation and number.
7. **Reconcile.** The reconciler checks each review (see "How the reconciler checks a review"), then compares every decision the review reports with each active order: complied, broken or not applicable. Each break gets a proposed severity (see "Severity"). The panel shows the verdicts and how far behind real time the review is.
8. **Confirm.** Quality confirms or changes each verdict and severity, with a reason, and closes the finding with a signature. The AI never sets or confirms a severity.
9. **End.** An order ends on its end date or by a signed rescission, which takes both signatures like a new order.

## Order types

Every order names something the game trail records. The console's order builder offers only events, options, research and rooms that appear in past sessions.

| Type | Example | Checked against | Broken when |
| --- | --- | --- | --- |
| Priority | Complete research A before research B; build room A before room B | RESEARCH and BUILDING completions | B completes before A |
| Limit | No away mission below 60% success chance | AWAY MISSION success chance | a mission's recorded chance is below the limit |
| Prohibition | No combat unless ambushed; never choose option X at event E | COMBAT (won, lost, ambush); DECISION | combat ends with no ambush; option X is chosen at E |
| Required choice | At event E, choose option O | DECISION and DIALOGUE CHOICE | event E occurs and another option is chosen |

## What the summarizer needs

Today the summarizer reads Audit Trail Viewer exports only, so its reviews don't yet include the captain's decisions. Its job doesn't change; it gains a second kind of input:

- **Game Input Trail exports.** The script lists each decision as its own fact, with its event ID and details, marked [REVIEW], so the model has to cite every one. The existing check already fails a draft that leaves a [REVIEW] fact uncited.
- **Short windows, brief facts.** It reviews the decisions made since its last review, at most 4 per window. Each fact gives the event, the option chosen and the options offered, without the surrounding dialogue, and each statement is 12 words or fewer. Stage 1 showed this is both faster and more faithful.
- **The same model, settings and checks.** qwen3.5:4b on 127.0.0.1, temperature 0, fixed seed, thinking off, a versioned prompt. Nothing new is asked of the model: it words facts the script computed and cites them.

## How the reconciler checks a review

The reconciler uses a review only if all of these pass:

1. **Its own checks passed.** The draft's check line reads PASSED. A failed draft isn't used: the window is reviewed again, and a second failure goes to Quality.
2. **Same input.** The draft's input fingerprint (SHA-256) matches the export it was made from.
3. **Nothing left out.** Every decision in the export is cited in the draft. A decision the review missed goes into the next review and, if missed again, to Quality, so an omission by the model can't hide a break.
4. **Faithful wording.** Each statement that cites a decision describes it as the record does: the same option, research, room or result. A mismatch is flagged for Quality, so the review a person reads matches the record.
5. **Timing from code.** Code confirms each decision came after acknowledgment and inside the order's window.

It then takes each decision as the review reports it, the script's fact and the statement citing it, and checks it against every active order.

## The real-time challenge

A verdict can't be fresher than the latest review. Every step in the loop is code except one:

| Step | Time |
| --- | --- |
| The recorder reads the game's log | Every 2 seconds |
| Export, facts, checks, reconciler, panel | Code: about a second or less each, to be measured |
| The model words the facts | **The step to solve.** It shares the 6 GB RTX 2060 with the game, or runs on the four-core i5-4670K |

The proposed solution:

- **Review as decisions happen.** Each new decision starts a review of everything since the last one. If a review is still running, the next waits and takes everything that piled up, so the model is never more than one review behind and the backlog can't grow.
- **Show the lag.** The panel shows the time the review has reached, so the captain and Quality always see how close to real time the loop is.
- **Close every session.** When the game closes, any decision no window review covered is reviewed then, so every decision is covered before the findings go to Quality.
- **Measured in stage 1.** During play the graphics card has no room for the model, so reviews run on the processor: about 36 seconds for a window of 4 decisions with brief facts. With the game closed, the graphics card takes about 4 seconds. The game held its 30 fps cap, with occasional hitches the player judged acceptable.

### Options considered

| Cadence | For | Against |
| --- | --- | --- |
| **Each new decision, merged while the model is busy (proposed)** | As close to real time as the model allows; the backlog never grows | The most model runs during play |
| Every few minutes | Steady, predictable load | Minutes behind, plus the model's time |
| Only while the game is paused | No load while playing | Freshness depends on when the captain pauses |
| End of session only (the daily review today) | No load during play | Not real time |

## Measuring real time

Every verdict records when the decision happened, when its review started and finished, when the reconciler decided and when the panel showed it. Each test session prints a one-page report, US Letter in black and white:

- **Latency** from decision to verdict on the panel: median, 95th percentile and worst.
- **Review lag** across the session: how far behind real time the review ran.
- **Game impact:** frame times and graphics memory with reviews idle and running, from MangoHud and nvidia-smi logs.
- **Coverage:** decisions covered by window reviews, by the review at the end of the session, and left to Quality.
- **Review quality:** drafts that failed their own checks, and omissions and wording mismatches the reconciler caught.

Proposed targets, to be confirmed by stage 1:

- An order reaches the panel within 10 seconds of approval.
- The median time from decision to verdict is 60 seconds or less.
- The game keeps its frame cap while reviews run.
- Every decision is covered by a passed review by the end of its session.

## Severity

The risk class Quality approves sets the starting severity:

| Risk class | Starting severity |
| --- | --- |
| High | Critical |
| Medium | Major |
| Low | Minor |

Code then applies three adjustments, in this order:

1. **Before acknowledgment:** a decision made before the captain acknowledged the order is a **Note**, not a violation.
2. **Harm:** a broken limit whose away mission failed, or a broken prohibition whose combat was lost, goes up one level.
3. **Repeats:** the third and later breaks of the same order in one session go up one level.

Levels run Note, Minor, Major, Critical; nothing goes above Critical. Quality can change any proposed severity, including to "not a violation" when the game forced the event, but must record why.

## Records and integrity

- **Orders register:** one append-only, hash-chained record on Linux beside the other trails, with daily anchors like the access trail. It uses the Event ID Standard under a new application code, GOV (source POPOS1-GOV-01).
- **One record per step:** request, approval or rejection, transmission, acknowledgment, review used, reconciler verdict, finding, confirmation and rescission. Each record holds who (printed name), when, what and why, and each signature its meaning.
- **Reviews kept:** every review the reconciler uses is kept with its export, fingerprint and the device that ran the model (graphics card or processor), so any verdict traces back to the review and to the record behind it. Stage 1 found the same input gives identical drafts on one device but slightly different drafts across devices.
- **The summarizer joins the compliance path:** changing its model, settings or prompt now takes two signatures and a rerun of its tests.
- **One clock:** every time comes from the Linux clock, so the laptop's clock cannot shift when an order took effect.
- **Citable game events:** Game Input Trail adopts the Event ID Standard (its code, GIT, is already registered), so reviews and verdicts cite the exact decision.
- **Drafts and records:** reviews and verdicts are drafts. Quality's signed confirmation is the record.

## Security

- **Transport:** SSH from Windows, key-only, home network only, as in Game Access Control 0.3. Remote access is off now, so it is set up again for prototyping.
- **One command only:** the laptop's key is restricted on Linux to a single forced command, the governance tool, so it can run nothing else.
- **Signatures:** checked on Linux against each person's own password and group membership: data-owners for requests, a new quality group for approvals and confirmations.
- **The model stays local:** Ollama listens on 127.0.0.1 only, and the summarizer already refuses any other address.
- **Safety reminders:** remote access opens a door, so it stays on the home network and the same script removes it. The stage 1 tests run the game and the model on one graphics card: log its temperature with its memory, and stop a test if it nears the card's own slowdown temperature, which nvidia-smi reports.

## What changes

| Program | Where | Change |
| --- | --- | --- |
| Governance Console G0.1.0 | Windows | New: lab system picker, Star Trek Command module, requests, approvals, confirmations |
| Governance core G0.1.0 | Linux | New: orders register, signature checks, reconciler, Starfleet Command panel |
| Game Input Trail 0.3.0 | Linux | An event ID on every row; the viewer exports a time window from the command line |
| AI Review Summarizer, next minor version after A0.2.2 | Linux | Reads Game Input Trail exports, with each decision a [REVIEW] fact; reviews short windows during play |
| Game Access Control 0.5.0 | Linux | Starts the panel with the game; holds the launch while an order waits for acknowledgment |
| Event ID registry | Repo | Registers GOV |

New test account: one Quality approver, added to the quality group. No passwords go into any file.

## Build stages

Each stage ends with its challenge tests recorded in the decision log.

1. **Measure the budget (done 7 December 2026).** Before building, measure graphics memory and frame times with the game alone, the model alone and both together, and the time for one window review on the graphics card with the game closed, with it running, and on the processor. The numbers set the cadence and confirm the targets.
2. **Linux core.** Orders register, groups, signatures and the command-line tool. Tests: self-approval refused, the wrong group refused, a wrong password counted, a tampered register detected.
3. **Windows console.** The console over SSH with the one-command key. Tests: every step marked remote with its address; a second command through the key refused.
4. **Starfleet Command panel.** Shows active orders, verdicts and the review's lag, and records acknowledgments; Game Access Control holds the launch until new orders are acknowledged. First check: whether the COSMIC desktop lets the panel stay on top of the game. If not, the panel docks beside a windowed game and new orders also arrive as notifications.
5. **Game Input Trail 0.3.0.** Event IDs on every row; a command-line export of a time window.
6. **AI Review Summarizer.** Game Input Trail exports and window reviews. Tests: a recorded session reviewed in windows with every check passing and every decision cited.
7. **Reconciler.** Known-answer tests for each order type, complied and broken, plus the acknowledgment, harm and repeat rules. Challenge tests: drafts damaged on purpose (a failed check, a changed input, a missing decision, a misnamed option), each of which it must refuse or flag.
8. **Real run.** One order of each type approved, a session played, the performance report printed, every verdict and severity confirmed, screenshots taken, and the page and README updated.

Later: orders shown inside the game through the mod, after a feasibility check.

## Amendment: ALL STOP (7 December 2026)

Decided by the user on 7 December, after stages 1 to 5.
- **What it is:** an order may be marked **ALL STOP on a breach**, for non-compliances that must halt play, such as a prohibited dialogue option. It tests the loop's reaction time.
- **What triggers it:** the reconciler, through the AI review loop, finds such an order broken.
- **What happens:**
  - the game freezes in place, with nothing lost;
  - the Starfleet Command panel shows ALL STOP, with a notification;
  - the register records the stop, with the loop's reaction time from the decision.
- **Release:** only Quality may release it, with a signature, and the game then continues where it was.
- **Expected reaction time:** about the AI review's 36 seconds plus a few seconds, because the stop waits for the review, as the loop requires.

## Stated plainly

A home prototype. A video game stands in for a lab system, its decisions for lab actions, and Starfleet orders for approved changes. Nothing touches the work instrument. The AI model only words facts the script computed; it decides nothing. The reconciler's verdicts come from the decisions the review reports, checked against the record, and become records only when Quality confirms them. How close to real time the loop gets depends on the model's speed on this PC, which stage 1 measures and the report states.
