# Finisher

Drives a coding agent until a game passes every gate, or progress stalls. No MCP.

Run: `python finisher.py GAME_DIR gates.json --agent "your-coding-cli"`
Test: `python test_finisher.py`

- **Gates** define "finished": builds, boots, can be won, can be lost, restarts. Write real playthrough checks, not placeholders.
- **Memory** keeps verified fixes. This is prompt-level learning, not weight training.
- **Cohorts** follow matriculation's senior/junior idea: juniors read senior lessons. No AReaL, similarity gate or first-graph import.
- The agent runs with your permissions. Use a container and a copy of the game.
