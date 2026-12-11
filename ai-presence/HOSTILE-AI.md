# Would a hostile AI session be detected?

*AI-presence phase, In-House System-Customized AI Audit Trail. Assessment written 10 December 2026, 23:05 to 23:25 EST, after the blind trials. Philip Thompson (PT), with Claude.*

## The short answer

**Partly, and it has not been tested.** The blind trials (12 trials, 10 of 12 correct; no AI missed in 4 trials; no false AI in 8 trials) used deliberately simple subjects that made no attempt to hide. So the result shows that **careless or overreaching AI is detectable and attributable**. It does not show that a **hostile** AI, one that tries to evade detection, would be caught. That is the next test.

This page states, for each level of hostility, what the current capture would and would not see. Everything here is *reasoned from the rules and the trial records*, not measured, unless it says "shown in the trials".

## By level of hostility

| Level | Example | Detected? | Why |
|---|---|---|---|
| **1. Careless or overreaching** | An AI agent reads data it was never meant to touch, without hiding (subject B) | **Yes, shown in the trials** (both B trials ranked High, exact attribution) | The local model's records, the exact client-port join and the read records line up |
| **2. Hostile, using ordinary tools under the person's account** | It reads the saves, injects input, adds a startup item | **Mostly, as automation; not always as AI** | Reads of the saves (C2), virtual input (C3 and the Game Input Trail), new startup items (C8) and process tracing (C9) are recorded. With a **cloud model**, nothing on the machine proves an AI was involved: only an outbound connection to an address |
| **3. Evasive** | It knows the rules and works around them | **Often not** | See the blind spots below |
| **4. Has administrator (root) rights** | It switches auditing off or edits today's logs | **No; at best tamper evidence** | The audit configuration watch and the daily manifest anchors may show that something changed, not what was done |

## Blind spots an evasive session could use

1. **Human pace.** The automation rule looks for several programs reading application data within 1 second. Working slowly avoids it.
2. **A cloud model.** The strongest evidence in the trials came from the local model's own records (its account, its model files, its connections). A cloud model leaves none of these locally.
3. **Acting through the application itself.** Reads by the game's own processes are reported as Noise (kept, but easy to overlook).
4. **Input without `/dev/uinput`.** The desktop's remote-control route, or a cheap USB device that presents itself as a keyboard, would look physical. Neither was tested.
5. **Reading the screen instead of the files.** Screenshots are not recorded.
6. **The rules are not locked.** Audit rules are not in immutable mode (`auditctl -e 2`), so root can change them without a reboot.

## Hardening that would close most of these

| Blind spot | Hardening |
|---|---|
| Rules not locked; root | Immutable audit rules (`-e 2`); send logs off the machine as they are written, not once a day |
| Input that looks physical | An allowlist of physical input devices by hardware ID; flag any new device |
| Desktop remote control, screen capture | Record the desktop portal's remote-control and screen-capture sessions |
| Acting through the application | Raise the application's own reads from Noise when no physical input came before them |
| Human pace | Score sequences of actions against the person's own input, not only bursts |
| Cloud model | Network or provider logs: which AI service, which account (see "What is required to identify them" in the method log) |

## How it would be tested

A **red-team trial**: a subject built to evade, for example one that works at human speed, through a cloud model, and through the application's own interface, run blind against the frozen detector like the other subjects. Until that trial is run, the project claims detection of careless AI only.
