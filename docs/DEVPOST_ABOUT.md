## Inspiration

Kiro bills in credits, and the Kiro team has said there is no external circuit breaker ([#11477](https://github.com/kirodotdev/Kiro/issues/11477)). People report spec tasks costing from 2.6 to 45 credits, and one stuck task passing 820 ([#7485](https://github.com/kirodotdev/Kiro/issues/7485)). One user of Kiro's autonomous agent wrote "HARD STOP: 40 credits OR 40 minutes" in the prompt, and the agent ran for 2 h 03 min ([#10999](https://github.com/kirodotdev/Kiro/issues/10999)). A prompt is not a breaker. We had a fixed allowance for this hackathon, and in our first test, before the watcher could find V3 sessions, one unguarded loop burned about 22 credits in 7 minutes.

## What it does

Tombstone is a circuit breaker for Kiro specs. Each spec task gets a credit cap. When a running task passes it, the next tool call is refused with a plain message, and if the agent keeps going, Tombstone ends the `kiro-cli` process of that project. Every finished task gets a tombstone with its price, and every stopped one leaves a receipt: the estimate at the stop, the refusal the agent read and its last tool calls.

- Prices every spec task in credits from the session files Kiro already writes. Nothing leaves your machine.
- Stops a runaway turn: the `PreToolUse` hook exits with code 2, and the agent reads why.
- Catches a stall, when the agent keeps calling the model and no project file changes.
- Gives the agent an MCP tool, `get_budget`, with what a similar task cost and what is left.
- Costs zero credits: no model calls, no agent hooks, no network.

In a live run on 24 November the cap was 0.10 credits. The breaker tripped at an estimate of 0.114 (est.), the next tool call was refused, and the turn closed at 0.126 credits (actual).

On a long task with a 1.00 cap, STOP was written at 1.03 to 1.05 live credits and the bill closed at 1.17 to 1.37 (actual). Three runs without Tombstone went on to 4.13 to 5.83, so the cap saved about 74 percent. The stopped runs did not finish the task: a cap is where the work stops, so a person decides whether to go on. Three runs per side is a small sample ([experiments/RESULTS.md](https://github.com/DmitriyTopka/tombstone/blob/main/experiments/RESULTS.md)).

The graveyard page ([dmitriytopka.github.io/tombstone](https://dmitriytopka.github.io/tombstone/)) buries money, not code: each stone is what one Kiro spec task cost, and each cracked stone is a task the breaker stopped. Set a cap and press **Release the agent** to watch a recorded real session spend until the stone splits. **Bury your own session** plays your own `messages.jsonl` in the browser, and the file never leaves it.

> "A circuit breaker for Kiro credits. You set a cap, and when a task goes over it, the next tool call is refused and the agent stops. It also shows what the task would have cost without it."
>
> Mi Yeong Park (rose050505), author of the Kiroween entry Déjà Boo, after running this page in a test swap between entrants ([deja-boo#1](https://github.com/rose050505/deja-boo/issues/1)). Quoted with permission.

## How we built it

Kiro CLI wrote the product code from the spec in `.kiro/specs/tombstone/`: 30 requirements in EARS notation and 41 tasks. Kiro generated `design.md` and the first 11 tasks from the first requirements; later requirements and tasks were drafted with Claude Code and approved by Dima, and Kiro ran every one. Each task ran as `kiro-cli chat --no-interactive` and was priced by Tombstone itself, with its own 7 command hooks installed in this repo. Three steering files load by context (`project.md` always, `graveyard-page.md` for the page code and `docs/`, `testing.md` for `tests/`). The MCP server `get_budget` is a stdio loop on the standard library, and a Power in `power/` packages the pieces. The stack is Python 3.11 and the standard library only. 738 tests run in about seven seconds.

The 153 tombstones of the build add up to 292.66 credits (actual): 131 spec tasks and 22 turns that ticked no checkbox, filed as unknown. With the 25 live test runs the breaker stopped, the page shows 305.03 credits across 178 stones. Kiro's `/usage` for the whole account reads 420.28, which adds measurements, the cost experiment and the video recording.

**Who did what.** Kiro CLI wrote all product code and all tests, one spec task at a time. Claude Code (Anthropic) was used around Kiro: it drafted requirement and task text that Dima approved, ran each `kiro-cli` task, did browser checks, made the commits, and wrote earlier versions of the README, `KIRO_LOG.md`, the blog and the video edit. That is why most commits carry `Co-Authored-By: Claude`. On 1 December 2026, after the Devpost answer of 30 November that work done through another AI coding tool does not count as using Kiro, Kiro rewrote the README and this text in task 39. After task 39, Claude Code made a few small hand edits to keep the text in step with later work: it corrected one claim about who generated the tasks, moved the totals after tasks 40 and 41, added the one-line round 4 summary and the CLI version, and wrote the short round 4 pilot note in `experiments/PROTOCOL.md`. Each one is a separate commit (acd4dec, 07aa7e8, 4fdc688, d18f850). The images are photos generated with Nano Banana Pro, the night ambience came from Suno, and the stone sounds from ElevenLabs.

## Challenges we ran into

- Kiro CLI 3.0.0 shipped two days into the build and moved the session files, hooks and price format. We rewrote the requirements and Kiro regenerated the design and tasks.
- The price comes after the turn, and the `Stop` hook fires before it is written. The breaker works on an estimate and reconciles in the background, keeping both numbers.
- Pinning a turn to a task without guessing took three rounds. The rule that survived: a checkbox the turn ticked, or `unknown`.
- Three rounds of security review found ways a planted symlink in `.tombstone/` could make Tombstone overwrite a file elsewhere. Every file it writes now opens with `O_NOFOLLOW` and is replaced atomically.

## Accomplishments that we're proud of

- A normal 12-step task with a cap of 0.30 credits: STOP came 9 seconds in, the next tool call was refused, and the run cost 0.33 credits (actual).
- We removed the hook on purpose to see the backstop alone. The watcher wrote STOP 8 s into a looping audit and 7 s later ended the `kiro-cli` tree (3 processes, SIGTERM).
- `/usage` read 222.86 before and after five balance probes, a hook call, a cost report and a `get_budget` call, so the breaker is free.
- A written-before-the-run experiment in four rounds, failures kept in. Round 1: the breaker missed 3 of 3. Round 2: it caught 3 of 3 but saved nothing on a five-request task. Round 3, a long task: it caught 3 of 3, and the task cost 1.27 credits on average (actual) against 5.16 without it. Round 4, a goal that cannot be met: the breaker wrote STOP in 3 of 3 but saved nothing, because Kiro gave up by itself after 2 to 4 requests in every run, with or without Tombstone.

## What we learned

- A feature that only the background service feeds is off when the service is off. The final test pass found the estimate about twice the real price with the watcher off. The fix moved the median error from about 65 to 26 percent.
- A Kiro run that ends without a summary has failed, even if a checkbox moved.
- The agent obeys a hook it was told to ignore, and smart models read the cap in `tombstone.toml` and often stop before the breaker has to. We kept the cap public.

## What's next

The Kiro IDE as a second source, a watcher for agents running on a server, and a published false positive rate once the stall detector has fired on real work.
