import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]

def test_reference_calc_all_match():
    r = subprocess.run([sys.executable, str(HERE / "reference_calc.py"), "--sb", str(HERE / "inputs" / "solution_b")], capture_output=True, text=True, cwd=HERE)
    assert r.returncode == 0, r.stderr
    last = r.stdout.strip().splitlines()[-1]
    assert last == "all match", r.stdout
    assert r.stdout.count("OK ") >= 56 - 11   # golden "checks" list
