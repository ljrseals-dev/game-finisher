"""Uses a scripted stand-in for the coding agent."""
import json, sys, tempfile
from pathlib import Path
from finisher import finish

t = Path(tempfile.mkdtemp())
(t / "game").mkdir()
(t / "game/game.py").write_text("WIN = False\nLOSE = False\n")
gates = [{"name": "win", "cmd": f'"{sys.executable}" -c "import game; assert game.WIN"'},
         {"name": "lose", "cmd": f'"{sys.executable}" -c "import game; assert game.LOSE"'}]
(t / "gates.json").write_text(json.dumps(gates))
(t / "agent.py").write_text('''import sys, re
from pathlib import Path
gate = re.search(r"check '(\\w+)'", sys.stdin.read()).group(1).upper()
p = Path("game.py")
p.write_text(p.read_text().replace(gate + " = False", gate + " = True "))
print("NOTE: set " + gate)
''')
cmd = f'PYTHONDONTWRITEBYTECODE=1 "{sys.executable}" "{t}/agent.py"'
import os; os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
done, turns, _ = finish(t / "game", t / "gates.json", cmd, t / "mem")
assert done and turns == 2
(t / "game/game.py").write_text("WIN = False\nLOSE = False\n")
done, turns, _ = finish(t / "game", t / "gates.json", "echo nothing", t / "mem", patience=3)
assert not done and turns == 3
print("2 scenarios passed")
