from classification import peut_etre_toxique


def test_clause_courte_ecartee():
    assert not peut_etre_toxique("Article 5 - Divers")


def test_clause_banale_ecartee():
    assert not peut_etre_toxique("Les présentes conditions sont rédigées en langue française et signées par les deux parties.")


def test_clause_a_risque_gardee():
    assert peut_etre_toxique("La Banque peut modifier ses tarifs à tout moment, sans en informer le client.")
    assert peut_etre_toxique("Le client renonce à tout recours contre la banque en cas de litige quel qu'il soit.")
