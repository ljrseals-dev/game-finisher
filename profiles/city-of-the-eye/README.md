# City of the Eye completion profile

This profile is intentionally stored in the Game Finisher repository, outside the game directory. Game Finisher's README requires the gate file to remain outside `GAME_DIR` so the coding agent cannot weaken its own acceptance criteria.

## Run

From a trusted, disposable checkout of `The-City-of-the-Eye`:

```bash
python finisher.py /absolute/path/to/The-City-of-the-Eye profiles/city-of-the-eye/gates.json --agent "YOUR_CODING_AGENT_COMMAND" --patience 12
```

Replace the agent command with an installed coding-agent CLI that reads its task from stdin and edits only the supplied game checkout. Run in a disposable container with no ambient credentials and no network unless explicitly needed.

## Acceptance contract

The profile currently verifies CMake configuration/build, CTest, and scene validation. It also deliberately includes two failing-until-implemented gameplay gates:

- A complete Outer Circuit Gate playthrough that can be won, can be lost, and can restart cleanly.
- Deterministic replay from the same explicit seed and input sequence.

Do not remove or weaken these gates to obtain a green result. Implement the runtime and the acceptance harness at `tools/acceptance/playthrough.py`. The harness must exercise the actual game runtime, not merely assert that a source file or executable exists.

## Game scope

The first release-quality vertical slice is Module 1 — Outer Circuit Gate. It must include a real player-controlled marble, fixed-step simulation, collision response against the authored scene, goal trigger, failure/loss condition, restart, deterministic seed/replay, and a playable presentation. The existing 2D scene is explicitly a prototype; do not relabel it as a finished 3D level.

After Module 1 passes, continue the existing build plan through Solomon's Porch, Embedded Kernel Fields, Optical Canal, Interer Architect District, and Fracture Zone. Preserve the narrative and tone contract. No telemetry. No fake green gates. Record every command and result.

## Current known blocker

The repository currently has no tracked `engine/` directory, and its CMake project only builds a header-compilation smoke executable plus scene-data tests. The missing gameplay acceptance harness is intentional: Game Finisher must keep working until real gameplay behavior exists.
