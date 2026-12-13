"""Lot 1, étapes 4 et 5 : trier les contrats et pré-remplir contrats/sources.csv.

Le script lit chaque contrat de contrats/, devine la banque et le type de document,
propose de GARDER (5 à 8 conventions de compte de particuliers) ou d'ÉCARTER
(non bancaire, carte seule, avenant, contrat professionnel...).

Usage, depuis la racine du projet :
    python src/preparer_sources.py              # rapport seul : ne modifie RIEN
    python src/preparer_sources.py --appliquer  # déplace les écartés dans contrats/_ecartes/
                                                # et écrit contrats/sources.csv
    python src/preparer_sources.py --max 6      # garder 6 contrats au lieu de 8 au plus

Les déplacements sont réversibles (rien n'est supprimé). Relire le rapport avant --appliquer.
"""
import argparse
import csv
import re
import shutil
from datetime import datetime

from config import DOSSIER_CONTRATS, FICHIER_SOURCES
from extraction import lire_fichier, lister_contrats

COLONNES = ["fichier", "banque", "pays", "type_contrat", "url", "date_telechargement"]
DOSSIER_ECARTES = DOSSIER_CONTRATS / "_ecartes"

# Mots qui trahissent un document bancaire (comptés sur tout le texte)
MOTS_BANCAIRES = [
    "convention de compte", "compte de dépôt", "compte de depot", "établissement de crédit",
    "banque", "virement", "prélèvement", "carte bancaire", "découvert", "iban",
    "relevé de compte", "chèque", "agios",
]
SEUIL_BANCAIRE = 25   # en dessous : probablement non bancaire

# Banques reconnues dans le texte (première page + nom de fichier pèsent plus lourd)
BANQUES = {
    "CIC": r"\bcic\b",
    "Crédit Agricole": r"cr[ée]dit agricole",
    "Caisse d'Épargne": r"caisse d'[ée]pargne|\bcebpl\b",
    "BNP Paribas": r"bnp paribas",
    "Société Générale": r"soci[ée]t[ée] g[ée]n[ée]rale",
    "LCL": r"\blcl\b|cr[ée]dit lyonnais",
    "Crédit Mutuel": r"cr[ée]dit mutuel",
    "Banque Populaire": r"banque populaire",
    "La Banque Postale": r"banque postale",
    "HSBC": r"\bhsbc\b",
    "Crédit du Nord": r"cr[ée]dit du nord",
    "Boursorama": r"boursorama",
    "Fortuneo": r"fortuneo",
    "Hello bank!": r"hello bank",
    "ING": r"\bing direct\b|\bing bank\b",
    "Monabanq": r"monabanq",
    "N26": r"\bn26\b",
    "Revolut": r"revolut",
    "Nickel": r"\bnickel\b",
    "Banque Palatine": r"banque palatine",
}

# Priorité de conservation : plus petit = plus utile pour le projet
PRIORITE = {
    "convention_compte_particulier": 1,
    "conditions_generales_banque": 2,
    "convention_compte_mineur": 3,
}


def _norm(texte: str) -> str:
    return texte.lower().replace("’", "'")


def deviner_banque(nom: str, texte: str) -> str:
    debut = _norm(texte[:3000]) + " " + _norm(nom)
    ensemble = _norm(texte)
    meilleur, score_max = "", 0
    for banque, motif in BANQUES.items():
        score = 5 * len(re.findall(motif, debut)) + len(re.findall(motif, ensemble))
        if score > score_max:
            meilleur, score_max = banque, score
    return meilleur


def deviner_type(nom: str, texte: str, score_banque: int) -> str:
    n = _norm(nom)
    debut = _norm(texte[:1500])
    if score_banque < SEUIL_BANCAIRE:
        return "non_bancaire"
    if "avenant" in n or debut.lstrip().startswith("avenant"):
        return "avenant"
    if re.search(r"\bpro\b|professionnel|entreprise|entrepreneur|\bpro[-_ ]", n) or \
            re.search(r"compte courant", n):
        return "convention_compte_pro"
    if "mineur" in n:
        return "convention_compte_mineur"
    if "carte" in n and "compte" not in n:
        return "conditions_carte"
    if "distance" in n:
        return "banque_a_distance"
    if re.search(r"convention[-_ ]de[-_ ]compte|convention[-_ ]compte|compte[-_ ]de[-_ ]d[ée]p", n):
        return "convention_compte_particulier"
    if re.search(r"convention de compte|compte de d[ée]p[ôo]t", debut):
        return "convention_compte_particulier"
    return "conditions_generales_banque"


def annee(nom: str) -> int:
    trouvees = re.findall(r"(20\d\d)", nom)
    return max(map(int, trouvees)) if trouvees else 0


def analyser(chemin) -> dict:
    texte = lire_fichier(chemin)
    bas = _norm(texte)
    score = sum(bas.count(m) for m in MOTS_BANCAIRES)
    type_contrat = deviner_type(chemin.name, texte, score)
    stat = chemin.stat()
    date = datetime.fromtimestamp(getattr(stat, "st_birthtime", stat.st_ctime)).strftime("%Y-%m-%d")
    return {
        "chemin": chemin,
        "fichier": chemin.name,
        "banque": deviner_banque(chemin.name, texte),
        "type_contrat": type_contrat,
        "caracteres": len(texte),
        "score_bancaire": score,
        "annee": annee(chemin.name),
        "date_telechargement": date,
    }


def choisir(docs: list[dict], maximum: int) -> set[str]:
    """Garde au plus `maximum` contrats : d'abord les conventions de compte de particuliers,
    en variant les banques, en préférant les versions récentes."""
    candidats = [d for d in docs if d["type_contrat"] in PRIORITE]
    candidats.sort(key=lambda d: (PRIORITE[d["type_contrat"]], -d["annee"], -d["score_bancaire"]))
    gardes, banques_vues = [], set()
    for d in candidats:                       # 1er tour : une seule convention par banque
        if len(gardes) < maximum and (not d["banque"] or d["banque"] not in banques_vues):
            gardes.append(d)
            banques_vues.add(d["banque"])
    for d in candidats:                       # 2e tour : compléter si besoin
        if len(gardes) < maximum and d not in gardes:
            gardes.append(d)
    return {d["fichier"] for d in gardes}


def lire_existant() -> dict:
    """Renvoie {fichier: ligne} d'un sources.csv déjà rempli, pour ne pas écraser les saisies manuelles."""
    if not FICHIER_SOURCES.exists():
        return {}
    with open(FICHIER_SOURCES, encoding="utf-8-sig", newline="") as f:
        return {l["fichier"]: l for l in csv.DictReader(f, delimiter=";") if l.get("fichier")}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--appliquer", action="store_true", help="déplacer les écartés et écrire sources.csv")
    parser.add_argument("--max", type=int, default=8, help="nombre maximum de contrats à garder (5 à 8)")
    args = parser.parse_args()

    fichiers = lister_contrats()
    if not fichiers:
        print("Aucun contrat dans", DOSSIER_CONTRATS)
        return
    docs = []
    for f in fichiers:
        print("Lecture", f.name, "...")
        docs.append(analyser(f))
    gardes = choisir(docs, args.max)

    print(f"\n{'DÉCISION':<9} {'TYPE':<30} {'BANQUE':<18} {'SCORE':>6} {'CAR.':>8}  FICHIER")
    for d in sorted(docs, key=lambda d: (d["fichier"] not in gardes, d["type_contrat"], d["fichier"])):
        decision = "GARDER" if d["fichier"] in gardes else "écarter"
        print(f"{decision:<9} {d['type_contrat']:<30} {d['banque'] or '?':<18} "
              f"{d['score_bancaire']:>6} {d['caracteres']:>8}  {d['fichier']}")
        if d["caracteres"] < 200:
            print("          ⚠️ texte presque vide : PDF scanné ? (OCR nécessaire)")
    print(f"\n{len(gardes)} contrat(s) à garder. Banque '?' = à compléter à la main dans sources.csv.")

    if not args.appliquer:
        print("Rapport seul. Relire, puis relancer avec --appliquer.")
        return

    DOSSIER_ECARTES.mkdir(exist_ok=True)
    existant = lire_existant()
    lignes = []
    for d in docs:
        chemin = d["chemin"]
        if d["fichier"] not in gardes:
            shutil.move(str(chemin), str(DOSSIER_ECARTES / chemin.name))
            continue
        if chemin.name.lower().endswith(".pdf.pdf"):          # ex. « xxx.pdf.pdf » -> « xxx.pdf »
            chemin = chemin.rename(chemin.with_name(chemin.name[:-4]))
        ancien = existant.get(chemin.name, {})
        lignes.append({"fichier": chemin.name,
                       "banque": ancien.get("banque") or d["banque"],
                       "pays": ancien.get("pays") or "France",
                       "type_contrat": ancien.get("type_contrat") or d["type_contrat"],
                       "url": ancien.get("url") or "",
                       "date_telechargement": ancien.get("date_telechargement") or d["date_telechargement"]})
    lignes.sort(key=lambda l: l["fichier"].lower())
    with open(FICHIER_SOURCES, "w", encoding="utf-8", newline="") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
    print(f"\n✅ {len(lignes)} contrats gardés, {len(docs) - len(lignes)} déplacés dans {DOSSIER_ECARTES}")
    print(f"✅ {FICHIER_SOURCES} écrit. À COMPLÉTER À LA MAIN : colonnes banque (si vide) et url.")


if __name__ == "__main__":
    main()
