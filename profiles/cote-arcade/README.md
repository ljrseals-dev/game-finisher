# COTE arcade completion profile

This profile is stored in Game Finisher, outside the COTE checkout. Keep the gate definition and this profile outside `GAME_DIR`: the agent being driven must not be able to weaken its own acceptance criteria.

## Ground truth checked

- Game: [ljrseals-dev/Cote](https://github.com/ljrseals-dev/Cote)
- Existing implementation branch: `cote/gameplay-vertical-slice`
- Existing PR: [#2](https://github.com/ljrseals-dev/Cote/pull/2), open and draft when this profile was authored.
- BUILD-08 starting head: `6be8979ab134cf1fd42c1adf30105da1a1d5afd3`
- Current CI-verified COTE head: `5cdb1f4331f51a5921fa4652a8e2773bd15d9ef8`
- Engine: [ljrseals-dev/game-engine-files](https://github.com/ljrseals-dev/game-engine-files), pinned in COTE CI to `0199c71d0f620583e7d008612c5dce312208aaec`.

Do not reset or replace the existing implementation. Continue from the existing COTE branch and latest head; fetch and verify the branch before any edit. Preserve the approved diagonal overhead camera and existing gameplay, boss, opening, controls, and audio work.

## Current verified baseline

The previously verified BUILD-08 baseline records a successful C++17 build, 53 self-test assertions, headless smoke test, 3/3 CTest, and ASan/UBSan CTest. The current branch adds a fourth CTest end-to-end playthrough gate and an explicit CI step; use fresh run evidence for the latest head before claiming that new gate passed. The game contains a playable Mission 1-1 prototype with drone/defense waves, a fortress-core boss, victory/defeat model states, restart, deterministic simulation, studio/title/cinematic/menu/briefing flow, controller routing, and generated PCM music.

This baseline is not proof of a human playthrough. The COTE branch now includes `--acceptance-playthrough`, registered in CTest. It drives the production front-end dispatcher and `Game::Step` simulation with deterministic player inputs to exercise a complete boss victory, ordinary player defeat, restart after both outcomes, and deterministic replay. The gate must be checked on the latest CI-tested head; do not infer a pass from the source change alone.

## Run

Use two sibling checkouts so the CMake dependency path matches COTE's existing CI:

```bash
git clone https://github.com/ljrseals-dev/Cote.git
git -C Cote fetch origin
git -C Cote checkout cote/gameplay-vertical-slice
git -C Cote pull --ff-only origin cote/gameplay-vertical-slice

git clone https://github.com/ljrseals-dev/game-engine-files.git
git -C game-engine-files checkout 0199c71d0f620583e7d008612c5dce312208aaec

python3 finisher.py "$PWD/Cote" profiles/cote-arcade/gates.json \
  --agent "YOUR_CODING_AGENT_CLI" \
  --memory "$PWD/finisher-memory/cote" \
  --cohort senior \
  --patience 8
```

Replace the agent placeholder with a locally installed coding-agent CLI that reads the task from stdin and edits only the COTE checkout. Run inside a disposable container or isolated worktree with no ambient credentials. The agent inherits its process permissions. Do not expose GitHub write credentials, signing keys, home-directory secrets, or unrelated repositories to it.

Game Finisher itself has no MCP integration and does not fetch repositories. The operator must prepare the two checkouts and agent executable.

## Gate contract

The ordered gates are deliberately strict:

1. Configure against the pinned sibling engine checkout.
2. Build the actual C++17 desktop application.
3. Preserve and pass the existing gameplay and runtime-input self-tests.
4. Start headlessly with dummy SDL video/audio drivers.
5. Pass all registered CTest tests.
6. Produce the existing 960x540 gameplay screenshot.
7. Validate PNG signature, chunk CRCs, dimensions, and IEND using the external profile validator.
8. Pass `./build/cote --acceptance-playthrough`, which exercises opening, menu, instructions, briefing, boss damage stages, victory, defeat, restart, and deterministic replay through the production dispatcher and simulation.

The runtime acceptance mode has now been added to the COTE branch. Review it to ensure the script uses only ordinary `Game::Step` inputs and the shared production front-end dispatcher; it must not directly assign victory/defeat state, delete enemies by test-only shortcuts, or bypass the front end. Treat the gate as unverified until the latest COTE CI run passes.

Do not change this external gate file to make a failing game pass. If the command-line acceptance interface must change, update this profile only through a separate reviewed Game Finisher change with an explanation and equivalent or stronger coverage.

## Fresh COTE automated evidence

The current COTE implementation added the runtime playthrough CLI and CI executed it successfully on head `5cdb1f4331f51a5921fa4652a8e2773bd15d9ef8`:

- Push workflow #132: https://github.com/ljrseals-dev/Cote/actions/runs/51773120623 — PASS (build-test and sanitizer jobs).
- Pull-request workflow #133: https://github.com/ljrseals-dev/Cote/actions/runs/51773125427 — PASS (build-test and sanitizer jobs).
- The explicit `--acceptance-playthrough` command passed: front-end route, boss victory through scripted normal inputs, defeat through ordinary hostile simulation, restart after both outcomes, and deterministic replay.
- Reported simulation ticks: victory 1,523; defeat 2,093; replay 1,282.
- CTest: 4/4 passed, including `cote_end_to_end_playthrough`.
- ASan/UBSan CTest: 4/4 passed.

This is COTE CI evidence, not evidence that the Game Finisher agent loop was invoked. **Game Finisher CLI loop against COTE — NOT RUN** in this execution environment: the local container cannot resolve `github.com` for checkout and has no installed coding-agent CLI. The profile is ready for that local run; no FINISHED result is claimed.

## Release gates not automated here

A green headless run does not establish physical controller operation, audible hardware output, window/fullscreen behavior on real displays, or human playability. Keep the COTE desktop playtest record marked NOT RUN until a tester performs it and records OS, display, controller, audio device, mission outcome, defeat/restart, and evidence.

Do not claim commercial release readiness until packaging, independent QA, Atari/IP clearance, and transparent charitable-beneficiary/proceeds arrangements are addressed. The game's stated charitable purpose is AIDS-related work in Africa and Asia; do not invent beneficiaries or donation percentages.

## Known limitations of this profile

- This profile is a gate configuration, not an execution record.
- The final runtime playthrough gate is expected to fail on the current baseline because its CLI acceptance interface does not yet exist.
- Human desktop, physical controller, and audible hardware acceptance remain manual.
- A successful Game Finisher run means only that every configured automated gate passed; it does not waive manual release gates.
