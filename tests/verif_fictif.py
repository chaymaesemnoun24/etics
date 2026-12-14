"""Test d'intégration : classe le contrat fictif avec Ollama et compare aux réponses attendues.

Usage :  python tests/verif_fictif.py
Réglages (variables d'environnement) : ETICS_MODELE, ETICS_RAG, ETICS_PREFILTRE
"""
import csv
import json
import sys
import time
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
sys.path.insert(0, str(DOSSIER.parent / "src"))

from classification import charger_exemples, classer_clause   # noqa: E402
from config import MODELE_LLM, UTILISER_PREFILTRE, UTILISER_RAG   # noqa: E402
from decoupage import decouper   # noqa: E402


def main():
    texte = (DOSSIER / "data" / "contrat_fictif.txt").read_text(encoding="utf-8")
    with open(DOSSIER / "data" / "contrat_fictif_attendu.csv", encoding="utf-8") as f:
        attendu = {l["numero"]: l["toxique"] == "oui" for l in csv.DictReader(f, delimiter=";")}

    exemples = charger_exemples()
    debut = time.time()
    ok = tp = fp = fn = 0
    for c in decouper("fictif", texte):
        r = classer_clause(c["texte"], exemples)
        vrai = attendu[c["numero"]]
        ok += r["toxique"] == vrai
        tp += r["toxique"] and vrai
        fp += r["toxique"] and not vrai
        fn += (not r["toxique"]) and vrai
        signe = "OK " if r["toxique"] == vrai else "ERR"
        print(f"{signe} art.{c['numero']:>2} attendu={'oui' if vrai else 'non'} "
              f"LLM={r['toxique']} ({r['gravite']}) {r['justification'][:70]}", file=sys.stderr)
    duree = round(time.time() - debut, 1)
    bilan = {"modele": MODELE_LLM, "rag": UTILISER_RAG, "prefiltre": UTILISER_PREFILTRE,
             "accuracy": round(ok / len(attendu), 2),
             "precision": round(tp / (tp + fp), 2) if tp + fp else 0,
             "rappel": round(tp / (tp + fn), 2) if tp + fn else 0,
             "secondes": duree}
    print(json.dumps(bilan))


if __name__ == "__main__":
    main()
