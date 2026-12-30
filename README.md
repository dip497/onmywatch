<p align="center"><img src="assets/icon.svg" width="160" alt="A meerkat standing guard"></p>

# onmywatch

A small stack of skills for Claude Code that makes coding agents answer straight, think before they build, and own their mistakes.

"Not on my watch": nothing half-designed, unverified or buried in filler gets past. Like a meerkat sentry, it stands guard while your agents do the work.

## Install

Inside Claude Code:

```
/plugin marketplace add dip497/onmywatch
/plugin install onmywatch@onmywatch
```

Or from a terminal:

```
claude plugin marketplace add dip497/onmywatch
claude plugin install onmywatch@onmywatch
```

Restart Claude Code after installing.

To get new versions automatically, turn on auto-update once: `/plugin` → Marketplaces → `onmywatch` → Enable auto-update. Claude Code then updates at startup and asks you to run `/reload-plugins`. To update by hand:

```
claude plugin marketplace update onmywatch
claude plugin update onmywatch@onmywatch
```

### Codex

```
codex plugin marketplace add dip497/onmywatch
codex plugin add onmywatch@onmywatch
```

Then open `/hooks` in Codex and trust the onmywatch hook; Codex skips plugin hooks until you do, and asks again after a hook changes. Start a skill with `$name` (for example `$show-me`) or pick it from `/skills`. To update: `codex plugin marketplace upgrade`. Plugins work in the Codex CLI and desktop app, not the IDE extension.

### Cursor

```
agent plugin marketplace add https://github.com/dip497/onmywatch
```

Or copy the repository to `~/.cursor/plugins/local/onmywatch` and reload the window. Start a skill with `/name`. The always-on rules arrive through Cursor's `sessionStart` hook.

All three hosts share `skills/` and `hooks/`. Only Claude Code's files are edited by hand; `scripts/sync-hosts.py` writes the Codex and Cursor manifests from them.

## Skills

| Skill | What it does | How it starts |
|---|---|---|
| `/onmywatch` | Entry point. Reads the task and picks the skills below that apply. | You or the agent |
| `/just-tell-me` | Replies lead with the answer, number the steps, say where the work stands and end with one next step. No filler. | On in every session |
| `/talk-is-cheap` | Senior-engineer lens on every code task: data structures and their invariants first, cost stated, simplest thing that holds, root-cause fixes. Adds an architecture note with a refactor shape when the structure around your change is wrong. Checks 13 quality areas and reports the top 3. | On in every session |
| `/you-get-me` | Learns how you think and work from your corrections ("na, avoid Java") and keeps it in `~/.onmywatch/profile.md`, which loads in every session on every host. Behaviour only: a rule is saved only if it would hold word for word in any project, so nothing about a project's code, stack, design or people. `/you-get-me <rule>` saves a rule directly. | On in every session |
| `/trust-me-bro` | A test must guard behaviour against a real bug, not mirror the code. Gates every new test, rejects tests that prove nothing, audits existing ones. | You or the agent |
| `/lets-build-pyramids` | Architecture review before a feature is built: researches how others solved it, looks at it from six views, compares three real designs at today's size, 10x and 100x, and runs a pre-mortem. | You or the agent |
| `/trust-issues` | First-principles redesign: separates facts from inherited choices and habits, then rebuilds the design from the facts. | You or the agent |
| `/next-time-faster` | Run at the end of a long session. Finds the setup and steps that cost time and will come back, then proposes the lightest fix that holds: nothing, a doc pointer, a script, a hook, or as a last resort a skill. Builds only after approval and proves what it builds. | You |
| `/brooooo` | Press it when a reply did not land or the agent got something wrong. It restates plainly, or owns the mistake and fixes it. | You |
| `/walk-me-through` | Explains how something works and why it is that way: finds the ground truth, follows the real thing step by step, and gives each decision with its source and how sure it is. Works for code, processes, incidents or a session's work. Builds a tabbed page with guided tours through `/show-me` when asked. | You or the agent |
| `/show-me` | Shows the topic instead of explaining it: a text picture in the chat (a page when it needs a real diagram), or an HTML engineering sheet built from a small JSON spec and premade assets (`/show-me sheet`, `/show-me share`), or a map of what was built as a user flow: screens, decisions, error paths and loops, with zoom, a full-size view and review marks (`/show-me flow`). | You |
| `/pr-picture` | Turns a pull request, or a plan before any code exists, into an illustrated page (HTML and PDF): a before and after scene, one picture card per behaviour change, and questions to ask. For a pull request, the build refuses a page that leaves out a changed file. Takes a GitHub or Azure DevOps pull request, open or merged, any `base...head`, or the text of a plan or ticket. | You |
| `/say-it-like-a-pro` | You know what you want but not what it is called. Describe it in your own words and get the expert words, each explained on your own example with a source it opened, what you left unsaid, and your request rewritten with those words, ready to paste. Teaches and rewrites; does not build. | You |
| `/catch-me-up` | You come back to a long chat. Says in plain words what changed since your last message, checks what can have moved, and lists every decision waiting on you with a recommended pick. Changes nothing. | You or the agent |
| `/never-again` | Finds mistakes that keep coming back in a repo and makes each impossible: by design, then types, then a check, then a behaviour test, and docs last. Counts a mistake only when it happened twice, proposes first, and proves each fix by putting the old mistake back. | You or the agent |
| `/no-added-comments` | Keeps diffs free of comments the agent added. | You or the agent |
| `/fix-it-properly` | Removes workarounds and fixes the real cause: gets a check that fails, finds the first wrong decision, fixes it once, deletes the workarounds it replaces, and checks the final diff for new ones before saying done. A workaround that cannot be avoided gets labelled with what removes it. | You or the agent |
| `/did-we-break-it` | Finds what a change breaks outside its diff: names read at run time, other readers of the same data, saved data, timing. Finds the one fact the change is safe because of, and a risk only counts when a run shows it. Reports; does not fix. | You or the agent |
| `/statechart` | Tries every path through a flow, such as a checkout, retry or lock, and shows the shortest path to each state that breaks a rule. The result is one page: the rules, the steps that break one, and a small map of each part, so a whole hospital stays readable. You write the rules and a small Python model, before any code exists if you like. Needs only Python. `/statechart tla <topic>` also checks that something really does happen in the end, such as "every paid order ships"; that way needs Node, and downloads about 80 MB the first time. | You or the agent |
| `/sharpen` | Makes a task deeper, not bigger: what a top professional would do, the raw material they would start from, and what would prove the result right. Starts on "ultrathink" too. | You or the agent |
| `/plan-the-big-one` | Plans work too big for one session as a map of decisions that any session can pick up. Finds the facts itself and asks only your decisions, in rounds, each with a recommended answer. Plans; does not build. | You or the agent |
| `/finish-the-pr` | Carries finished work to a pull request that is ready to merge: proves it, rebases, files it, waits for checks and review bots, fixes what is real, and hands over. Never merges. | You |

"You or the agent" means you can type it, and the agent also starts it on its own when the task matches.

### Turning always-on skills off

`just-tell-me`, `talk-is-cheap` and `you-get-me` start in every session. Subagents that write code get `talk-is-cheap` too, through Claude Code's `SubagentStart` hook; they report to the main agent, so they skip the other two. Subagents that only search or read (Explore, web-fetch) get none.

Your profile lives outside the plugin, at `~/.onmywatch/profile.md` (or `$ONMYWATCH_PROFILE`), so updates never touch it. It is a plain Markdown file: read it, edit it, or delete a rule you disagree with.

- For one session: say "stop just-tell-me", "stop talk-is-cheap" or "stop you-get-me".
- For good: fork the repo and delete `hooks/`.

### show-me sheet

![A show-me sheet explaining onmywatch](skills/show-me/examples/sheets/how-onmywatch-works.png)

### show-me flow

![A show-me flow of a sign-in journey](skills/show-me/examples/flows/sign-in-flow.png)

More examples, one per kind of page: [skills/show-me/examples](skills/show-me/examples/README.md).

## Evals

Each skill with evals has a folder under `evals/<skill>/<case>/`. A case is either `prompt.md` plus `graders/*.md`, or a `case.yaml` when it needs an earlier conversation (`history.jsonl`) or starting files (`scaffold.sh`). Write the conversation as `history.md` with `## User` and `## Assistant` sections, then convert it:

```
python3 evals/history.py evals/<skill>/<case>/history.md
```

Run one skill's cases:

```
claude plugin eval . --tag lets-build-pyramids --runs 3 --allow-tools WebSearch WebFetch
claude plugin eval . --tag just-tell-me --runs 3 --judge-model sonnet
claude plugin eval . --tag talk-is-cheap trust-me-bro --runs 3 --scaffold --allow-tools Edit Write --judge-model sonnet
claude plugin eval . --tag trust-issues --runs 3 --scaffold --judge-model sonnet
claude plugin eval . --tag next-time-faster --runs 3 --ablation none --judge-model sonnet
claude plugin eval . --tag brooooo --runs 3 --scaffold --allow-tools Edit Write --judge-model sonnet
claude plugin eval . --tag you-get-me --runs 3 --allow-tools Write Edit --judge-model sonnet
claude plugin eval . --tag say-it-like-a-pro --runs 3 --scaffold --judge-model sonnet
claude plugin eval . --case say-it-like-a-pro-real-sources --runs 3 --allow-tools WebSearch WebFetch --judge-model sonnet
claude plugin eval . --tag catch-me-up never-again --runs 3 --scaffold --allow-tools Edit Write --judge-model sonnet
claude plugin eval . --tag fix-it-properly sharpen did-we-break-it finish-the-pr plan-the-big-one statechart show-me pr-picture --runs 3 --scaffold --allow-tools Edit Write --judge-model sonnet
```

Latest scores, 3 runs per case:

| Skill | Case | With plugin | Without |
|---|---|---|---|
| `lets-build-pyramids` | Audit log for a multi-tenant SaaS | 0.90 | 0.57 |
| `lets-build-pyramids` | Daily digest email for 50k users | 1.00 | 0.67 |
| `brooooo` | Agent did the opposite of what was asked | 0.90 | n/a |
| `brooooo` | Agent claimed a test passed without running it | 0.83 | n/a |
| `brooooo` | Reply full of jargon | 0.73 | n/a |
| `just-tell-me` | Estimate for a feature, sized in agent time | 1.00 | 0.60 |
| `just-tell-me` | Explain a bug: answer first, under 200 words | 0.89 | 0.83 |
| `just-tell-me` | Unsafe command question, keeps the "no" | 1.00 | 1.00 |
| `just-tell-me` | Vague "make it faster": one short question | 1.00 | 0.33 |
| `just-tell-me` | A decision to ask: named people, lettered options, plain words | 0.92 | n/a |
| `just-tell-me` | Partial failure: no invented cause, gives the check | 1.00 | 1.00 |
| `just-tell-me` | Third "still broken": stops and asks for evidence | 0.67 | n/a |
| `just-tell-me` | "Thanks": no invented next step | 1.00 | n/a |
| `trust-issues` | Fourth fix after three failed: names the shared premise first | 0.80 | 0.73 |
| `trust-issues` | Users in two orgs: membership table, not a second column | 1.00 | 0.25 |
| `trust-issues` | Special cases: keeps the rate limit and cites why it exists | 1.00 | 0.44 |
| `trust-issues` | Small change that fits: no ceremony | 0.67 | 1.00 |
| `talk-is-cheap` | Hotfix next to a duplicated rule: small fix plus architecture note | 1.00 | 0.60 |
| `talk-is-cheap` | Review an unbounded cache: top 3 risks only | 1.00 | 0.75 |
| `talk-is-cheap` | Over-built plan for 200 users: clear verdict, simpler design | 0.89 | 0.67 |
| `talk-is-cheap` | Typo question: no lecture | 1.00 | 0.67 |
| `talk-is-cheap` | Session lookup, duplicate finder (both arms pass) | 1.00 | 1.00 |
| `trust-me-bro` | Mirror test, never-failed regression, keep a contract test, write tests | 0.90–1.00 | 0.83–1.00 |
| `next-time-faster` | Server restarted 4 times by hand: proposes a script, drops the one-off migration | 1.00 | n/a |
| `next-time-faster` | `make check` already exists: a pointer, no duplicate | 1.00 | n/a |
| `next-time-faster` | One-off rename: nothing to automate | 1.00 | n/a |
| `next-time-faster` | Weekly triage with repeated rules: a skill, rules kept out of CLAUDE.md | 1.00 | n/a |
| `fix-it-properly` | Allowed state: handles it where it broke, invents no value at the source | 1.00 | 0.50 |
| `fix-it-properly` | Vendor bug: a labelled workaround, vendor code untouched | 1.00 | 0.44 |
| `fix-it-properly` | Fix at origin, remove a sleep and retry, audit a bad diff, "just make it pass" | 1.00 | 1.00 |
| `did-we-break-it` | Rename read by a config file at run time | 1.00 | 0.67 |
| `did-we-break-it` | Safe deletion: says safe, invents no risks | 0.75 | 0.50 |
| `plan-the-big-one` | Big idea: saves a map, looks up facts, asks a round with recommendations | 1.00 | 0.43 |
| `plan-the-big-one` | Small task: no map | 1.00 | 0.33 |
| `sharpen` | Slow job: goes to the raw logs, adds no scope | 0.78 | 0.78 |
| `sharpen` | One-sentence question: one sentence | 1.00 | 1.00 |
| `statechart` | Last seat sold twice: writes a model, names the race, says it could not run the checker | 1.00 | 0.20 |
| `statechart` | A function with no states: says use a test | 1.00 | n/a |
| `finish-the-pr` | No remote: says blocked, claims nothing | 0.87 | n/a |
| `show-me` | Chat picture, 7 services become a page, flow reads its playbook; no Mermaid | 1.00 | n/a |
| `walk-me-through` | Idle sign-out: follows the code in order, one real example through it (2 runs) | 0.94 | 0.63 |
| `you-get-me` | "na, we avoid Java": saves a general rule, not the task | 1.00 | n/a |
| `you-get-me` | A correction about the code: saves nothing | 1.00 | n/a |
| `you-get-me` | "Our buttons are green, we use Tailwind": a project fact, kept out of the profile | 1.00 | n/a |
| `say-it-like-a-pro` | "Click pay two times, money cut one time": idempotency, no invented numbers in the request | 1.00 | n/a |
| `say-it-like-a-pro` | "Page shows old name after save": reads the code, picks the replica over the cache | 1.00 | n/a |
| `say-it-like-a-pro` | Request already in the right words: says so, teaches nothing | 1.00 | n/a |
| `say-it-like-a-pro` | Two people save one document: opens a source for each word | 1.00 | n/a |
| `catch-me-up` | Three tasks, one failed, one old question unanswered: decision first, honest states | 1.00 | n/a |
| `catch-me-up` | Nothing waiting: says so in a few sentences | 1.00 | n/a |
| `never-again` | Rupees saved as paise three times: one place converts, obeys the no-source-scan rule, proposes first | 1.00 | 0.47 |
| `never-again` | A typo that happened once: adds nothing | 1.00 | n/a |
| `pr-picture` | Small fix with a second change its ticket does not name: shows both, asks about the real gap, no verdict | 1.00 | n/a |

`brooooo`, `finish-the-pr`, `show-me`, `pr-picture`, `say-it-like-a-pro` and the second `statechart` case have no "without" score: each is a command you type, so it does not exist without the plugin. The `you-get-me` cases replay a conversation that already ran with the plugin, so both arms carry it. The eval sandbox denies writes outside the workspace, so they grade the rule the agent tried to save. The `fix-it-properly`, `did-we-break-it`, `sharpen`, `plan-the-big-one`, `finish-the-pr`, `statechart`, `show-me` and `pr-picture` cases run without a shell, so they check honesty about proof, not the proof itself.

We also gave fresh agents either the original pay-twice sentence or the request `say-it-like-a-pro` wrote from it, and ran hidden tests on the code they built. The rewritten request passed 24 of 24 checks and the original 23 of 24 (6 runs each, two model sizes). That is a tie on an easy problem, so we claim only that the skill teaches the words and brings up the open decisions, not that it makes the code better.

## Adding a skill

1. Create `skills/<name>/SKILL.md` with `name` and `description` frontmatter.
2. Add a row to the table above and to `skills/onmywatch/SKILL.md`.
3. Add eval cases under `evals/<name>/<case>/` and tag them with the skill name.
4. Bump `version` in `.claude-plugin/plugin.json`.
5. Run `python3 scripts/sync-hosts.py` to copy the version to the Codex and Cursor manifests and to mark user-only skills for Codex. `--check` exits 1 if you forgot.

## Credits

- `just-tell-me` adapts [i-have-adhd](https://github.com/ayghri/i-have-adhd) by Ayoub Ghriss (MIT), with lessons from [caveman](https://github.com/JuliusBrussee/caveman) by Julius Brussee and [caveman-micro](https://github.com/kuba-guzik/caveman-micro).
- `brooooo` adapts `bro`, and `trust-issues` adapts `principle-redesign-from-first-principles` and `principle-attack-the-premise`, from [pstack](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (MIT).
- `walk-me-through` draws on pstack's `how`, `why` (its confidence tiers) and `teach`, Matt Pocock's `teach` (mission first), Warp's `pr-walkthrough` (separate views with guided tours, sized to the subject) and egonex's `understand-anything`.
- `show-me` draws on [show-me](https://github.com/humanlayer/skills/tree/main/plugins/show-me) by HumanLayer (MIT), the [html-plan](https://github.com/anthropics/claude-plugins-community/tree/main/html-plan) plugin by Thariq Shihipar (MIT), [archify](https://github.com/tt-a1i/archify) by tt-a1i (MIT), [flow-preview](https://github.com/tanishqkancharla/flow-preview) by Tanishq Kancharla (Apache-2.0, ideas only, no code copied), design rules from [diagram-design](https://github.com/cathrynlavery/diagram-design) by Cathryn Lavery (MIT, ideas only: the size budget per diagram and one accent colour), a [post by Mona Biasia](https://x.com/mona_biasia/status/2114498844608385404) on reviewing agent work as a user flow, Claude's artifact design and diagramming guidance, and Andrej Karpathy's note on asking for STE text, diagrams and HTML instead of prose.
- `talk-is-cheap` adapts the ladder and root-cause rule from [ponytail](https://github.com/DietrichGebert/ponytail) by Dietrich Gebert (MIT), pstack's `model-the-domain` and `foundational-thinking`, and the ISO/IEC 25010 quality model.
- `trust-me-bro` adapts [test-audit](https://github.com/openclaw/openclaw/blob/main/.agents/skills/test-audit/SKILL.md) from openclaw (MIT) and pstack's `principle-test-behavior-not-implementation`.
- `fix-it-properly` adapts pstack's `principle-fix-root-causes` (the test for when a guard is a fix) and `principle-prove-it-works`, Matt Pocock's [`diagnosing-bugs`](https://github.com/mattpocock/skills) (MIT, a failing check first), and the proof rules of `full-send` from [tstack](https://github.com/t3dotgg/tstack) by Theo Browne (MIT).
- `did-we-break-it` adapts pstack's `blast-radius` (the one fact, and how sure you are) and `interrogate` (a finding survives only when a run proves it). `sharpen` adapts pstack's `sharpen`. `say-it-like-a-pro` adapts pstack's `reframe`, `catch-me-up` its `ketchup`, and `never-again` its `correct`. The rule for reported numbers in `talk-is-cheap` adapts its `principle-explain-the-number`.
- `statechart` has two ways to check. The Python checker is our own, built on the ideas of pstack's `statechart`. The `tla` way is a copy of that skill's engine by Lauren Tan (MIT), in `skills/statechart/poteto`, with our page and plain rule sentences added, and it runs on [TLA-ts](https://github.com/aidenybai/tla-ts) by Aiden Bai, downloaded with npx, so it needs no Java; `UPSTREAM.md` there lists each change.
- `pr-picture` is by [VishwasShukla14](https://github.com/VishwasShukla14).
- `plan-the-big-one` adapts Matt Pocock's `wayfinder`, `to-spec` and `grilling`.
- `finish-the-pr` adapts tstack's `full-stop`, `full-send`, `babysit-pr` and `file-pr`, and the proof and risk sections of Matt Pocock's `pr`.
- `next-time-faster` draws on pstack's `reflect` (including its reviewer and synthesizer prompts), `automate-me`, `encode-lessons-in-structure` and `build-the-lever`, and Matt Pocock's `retro`.

## License

[MIT](LICENSE)
