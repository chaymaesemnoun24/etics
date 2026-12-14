from score import calculer_score


def test_exemple_du_readme_est_rouge():
    r = calculer_score(["forte", "moyenne", "moyenne", "faible"] + ["aucune"] * 16)
    assert r["score_densite"] == 12.0
    assert r["gravite_max"] == "forte"
    assert r["niveau"] == "rouge"          # une clause forte suffit
    assert r["nb_toxiques"] == 4


def test_contrat_propre_est_vert():
    r = calculer_score(["aucune"] * 20)
    assert r["score_densite"] == 0.0
    assert r["niveau"] == "vert"


def test_une_faible_sur_vingt_reste_vert():
    r = calculer_score(["faible"] + ["aucune"] * 19)
    assert r["niveau"] == "vert"


def test_orange():
    r = calculer_score(["moyenne", "moyenne"] + ["aucune"] * 8)   # 6 pts / 50 = 12
    assert r["score_densite"] == 12.0
    assert r["niveau"] == "orange"


def test_rouge_par_densite_sans_clause_forte():
    r = calculer_score(["moyenne"] * 10)                          # 30 / 50 = 60
    assert r["gravite_max"] == "moyenne"
    assert r["niveau"] == "rouge"


def test_liste_vide():
    r = calculer_score([])
    assert r["score_densite"] == 0.0 and r["niveau"] == "vert"
