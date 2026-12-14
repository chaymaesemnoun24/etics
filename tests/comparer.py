"""Lance verif_fictif.py pour 4 réglages (3B/7B x avec/sans RAG) et affiche un tableau.

Usage :  python tests/comparer.py
Prérequis : ollama pull qwen2.5:3b  et  ollama pull qwen2.5:7b ; références indexées.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "verif_fictif.py"
REGLAGES = [("qwen2.5:3b", "1"), ("qwen2.5:3b", "0"), ("qwen2.5:7b", "1"), ("qwen2.5:7b", "0")]

print(f"{'modèle':<12}{'RAG':<6}{'accuracy':<10}{'précision':<11}{'rappel':<8}{'secondes'}")
for modele, rag in REGLAGES:
    env = {**os.environ, "ETICS_MODELE": modele, "ETICS_RAG": rag}
    res = subprocess.run([sys.executable, str(SCRIPT)], env=env, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"{modele:<12}{rag:<6}ERREUR : {res.stderr.strip()[-200:]}")
        continue
    b = json.loads(res.stdout.strip().splitlines()[-1])
    print(f"{modele:<12}{'oui' if rag == '1' else 'non':<6}{b['accuracy']:<10}{b['precision']:<11}{b['rappel']:<8}{b['secondes']}")
