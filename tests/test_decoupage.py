from decoupage import decouper, TAILLE_MAX

CORPS = " Le client et la banque conviennent de ce qui suit, conformément aux dispositions applicables du contrat."


def test_deux_articles_donnent_deux_clauses():
    texte = f"Article 1 - Objet\n{CORPS}\nArticle 2 - Durée\n{CORPS}"
    clauses = decouper("c1", texte)
    assert len(clauses) == 2
    assert [c["numero"] for c in clauses] == ["1", "2"]


def test_ids_et_ordre():
    texte = f"Article 1 - Objet\n{CORPS}\nArticle 2 - Durée\n{CORPS}"
    clauses = decouper("c1", texte)
    assert clauses[0]["id"] == "c1_0001"
    assert [c["ordre"] for c in clauses] == [1, 2]


def test_titre_trop_court_est_fusionne():
    texte = f"Article 1\nObjet\nArticle 2 - Durée\n{CORPS}"
    clauses = decouper("c1", texte)
    assert len(clauses) == 1          # le titre seul est fusionné avec la suite


def test_clause_trop_longue_est_redecoupee():
    texte = "Article 1 - Long\n" + ("phrase de remplissage. " * 200)
    clauses = decouper("c1", texte)
    assert len(clauses) > 1
    assert all(len(c["texte"]) <= TAILLE_MAX for c in clauses)


def test_texte_sans_titre_est_decoupe_quand_meme():
    clauses = decouper("c1", "texte sans aucune numérotation. " * 100)
    assert len(clauses) >= 1
