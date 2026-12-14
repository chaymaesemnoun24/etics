from classification import valider


def test_valeurs_inconnues_sont_corrigees():
    r = valider({"toxique": "true", "categorie": "bidon", "gravite": "super"}, [])
    assert r["categorie"] == "desequilibre"
    assert r["gravite"] == "moyenne" and r["points"] == 3


def test_non_toxique_force_aucune():
    r = valider({"toxique": False, "categorie": "transparence", "gravite": "forte"}, [])
    assert (r["categorie"], r["gravite"], r["points"]) == ("aucune", "aucune", 0)


def test_toxique_sans_gravite_passe_a_faible():
    r = valider({"toxique": True, "categorie": "transparence", "gravite": "aucune"}, [])
    assert r["gravite"] == "faible" and r["points"] == 1


def test_references_inventees_sont_retirees():
    r = valider({"toxique": True, "categorie": "abusive_legale", "gravite": "forte",
                 "references": ["R212-1-3", "INVENTE"]}, ["R212-1-3"])
    assert r["references"] == ["R212-1-3"]


def test_reponse_vide_ne_plante_pas():
    r = valider({}, [])
    assert r["toxique"] is False and r["gravite"] == "aucune"
