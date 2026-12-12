"""Lê PLANOS de cena.py: `planos.py nomes` ou `planos.py total` (quadros do filme 3D)."""
import ast, re, sys
from pathlib import Path
t = (Path(__file__).resolve().parent/"cena.py").read_text(encoding="utf8")
P = ast.literal_eval(re.search(r"^PLANOS = (\{.*?\})", t, re.S | re.M).group(1))
print(" ".join(P) if sys.argv[1:] == ["nomes"] else sum(b-a for a, b in P.values()))
