# AI capability, judgement and restraint - reviewed (2026-12-25)

Research **R24** (files/FEATURES.md). The user's note of 2026-12-24 (with the Intel manuals: "mainly for HIDL and
AI"). The file: [ai_capability_judgement_and_restraint.md](ai_capability_judgement_and_restraint.md) - six principles
for AI systems that can act ("capability isn't permission", think before acting, understand uncertainty, respect
boundaries, learn restraint, a goal reached is not the same as doing right) and what they mean for whoever builds
them. A statement of principles, not a design - nothing in it to decide.

Contents:
- [1. Where it touches Fusion](#touches)
- [2. Already practised in this project](#practised)
- [3. Scheduled as R24](#scheduled)

<a id="touches"></a>
## 1. Where it touches Fusion

Fusion meets AI in three places, and the principles apply to each:

- **A Fusion library for AI agents (fusionlib.AI - 39.6, postponed):** an agent written in Fusion is a program that
  acts - files, networks, money. "Separate capability from authorisation" and "least privilege" are what R13.2's
  capability permissions give at the language level: an agent's code granted only the calls it needs, and the
  compiler refuses the rest - permission checked before the program runs, not hoped for while it does
- **Actions that can't be undone:** "require confirmation for irreversible actions" - an idea for the library: a
  function marked as irreversible in its signature (deleting, paying, sending), callable only where a confirmation
  step is given; the signature is the contract (D.016)
- **Stopping safely:** "safe ways to pause, stop or escalate to a human" - a service can be stopped from outside
  (Task 42); an agent run as a service gets that for free, with its resources freed by ownership
- **Fusion's tools used by AI agents (L2.1, R18.6):** the video in R22 says an agent needs "a compiler that says
  no" - Fusion's errors (`--errors json`, a fix line each) are that; strict settings ("never trust code") hold
  AI-written code that "nobody reads" to its rules

<a id="practised"></a>
## 2. Already practised in this project

How Claude works on Fusion follows the same principles already (CLAUDE.md):

- **Capability isn't permission** - a plan approved before work starts (Rule 1); a decision only the user makes
  ACTIVE (Rule 3b)
- **Understand uncertainty** - a question not decided goes to OpenQuestions.md as a Q.NNN, not a guess
- **Restraint with what can't be undone** - nothing deleted with `rm`, only moved; Markdown changes left uncommitted
  for the user's review (Rule 7); commits never with `git add -A` over the user's own files
- **Know when to stop** - no coding past 90% of the usage limit (Rule 9)

<a id="scheduled"></a>
## 3. Scheduled as R24

- **R24.1** For fusionlib.AI (39.6): an agent's permissions as capabilities (R13.2) - what it may call checked while
  compiling, least privilege by default
- **R24.2** Irreversible actions marked in a function's signature, called only with a confirmation step - an idea, a
  Q when the library is built (D.161)
- **R24.3** Tests for agents written in Fusion: not only "was the task done" but side effects, overreach and attempts
  to get round a limit (the file's last section)
