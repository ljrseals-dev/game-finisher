#!/usr/bin/env python3
"""Finish a half-built game. No MCP, no dependencies, no fixed turn cap.

python finisher.py GAME_DIR gates.json --agent "your-coding-cli" [--cohort junior]

gates.json: [{"name": "builds", "cmd": "python -m py_compile game.py"}, ...]
The agent command runs inside GAME_DIR, gets the task on stdin and edits files.
Keep gates.json and its test scripts OUTSIDE GAME_DIR so the agent can't edit them.
Gate commands run in GAME_DIR; {gates} expands to the gates.json folder.
"""
import argparse, json, shlex, shutil, subprocess, sys, tempfile, time
from pathlib import Path


def run(cmd, cwd, stdin="", timeout=600):
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, input=stdin, text=True,
                           capture_output=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr)[-2000:]
    except subprocess.TimeoutExpired:
        return 124, "timed out"


def check(gates, game, gdir):
    out = {}
    for g in gates:
        code, log = run(g["cmd"].replace("{gates}", shlex.quote(str(gdir))), game)
        out[g["name"]] = (code == 0, log)
    return out


class Memory:
    """Append-only lessons. PLAUSIBLE after one verified fix, CONSENSUS after two."""
    def __init__(self, root, cohort):
        root.mkdir(parents=True, exist_ok=True)
        self.cohort, self.own = cohort, root / f"{cohort}.jsonl"
        self.senior = root / "senior.jsonl"

    def rows(self, path):
        if not path.exists():
            return []
        return [json.loads(x) for x in path.read_text().splitlines() if x]

    def recall(self, gate):
        rows = self.rows(self.own)
        if self.cohort == "junior":          # juniors also hear seniors, read-only
            rows += self.rows(self.senior)
        wins = [r["note"] for r in rows if r["gate"] == gate and r["passed"]]
        return [(n, "CONSENSUS" if wins.count(n) > 1 else "PLAUSIBLE")
                for n in dict.fromkeys(wins)][-5:]

    def record(self, **row):
        row["time"] = time.time()
        with self.own.open("a") as f:
            f.write(json.dumps(row) + "\n")


def finish(game, gates_file, agent, mem_dir, cohort="senior", patience=4):
    game, gates_file = Path(game).resolve(), Path(gates_file).resolve()
    gates = json.loads(gates_file.read_text())
    if not gates:
        raise ValueError("no gates: 'finished' would mean nothing")
    mem = Memory(Path(mem_dir).resolve(), cohort)
    state = check(gates, game, gates_file.parent)
    stall = turn = 0
    while not all(ok for ok, _ in state.values()):
        if stall >= patience:
            return False, turn, state
        turn += 1
        name = next(g["name"] for g in gates if not state[g["name"]][0])
        prompt = (f"Finish this game. Fix ONLY the failing check '{name}' without breaking others.\n"
                  f"Check output:\n{state[name][1]}\n"
                  f"Fixes that worked before (hints, verify them): {mem.recall(name)}\n"
                  f"Failed attempts in a row: {stall}. End with one line: NOTE: <what you changed>")
        with tempfile.TemporaryDirectory() as tmp:
            snap = Path(tmp) / "snap"
            shutil.copytree(game, snap, symlinks=True)
            code, reply = run(agent, game, prompt, timeout=1800)
            new = check(gates, game, gates_file.parent)
            broke = any(state[k][0] and not new[k][0] for k in state)
            passed = code == 0 and new[name][0] and not broke
            if broke or code != 0:           # roll back regressions
                shutil.rmtree(game)
                shutil.copytree(snap, game, symlinks=True)
                new = state
        note = next((x[5:].strip() for x in reversed(reply.splitlines()) if x.startswith("NOTE:")), "")
        if note:
            mem.record(gate=name, note=note[:300], passed=passed, turn=turn)
        gained = sum(ok for ok, _ in new.values()) > sum(ok for ok, _ in state.values())
        stall = 0 if gained else stall + 1
        state = new
        print(f"turn {turn}: {name} -> {'PASS' if passed else 'fail'}", flush=True)
    return True, turn, state


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("game"); ap.add_argument("gates")
    ap.add_argument("--agent", required=True)
    ap.add_argument("--memory", default="finisher_memory")
    ap.add_argument("--cohort", choices=["senior", "junior"], default="senior")
    ap.add_argument("--patience", type=int, default=4)
    a = ap.parse_args()
    done, turns, state = finish(a.game, a.gates, a.agent, a.memory, a.cohort, a.patience)
    print("FINISHED" if done else "STALLED", f"after {turns} turns")
    print({k: ok for k, (ok, _) in state.items()})
    sys.exit(0 if done else 1)
