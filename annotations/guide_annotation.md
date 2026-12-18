# Guide d'annotation ETICS

Ce guide sert à annoter les clauses de `annotations/a_annoter.csv` de façon identique entre annotateurs.
Les annotations servent de référence pour mesurer la fiabilité du LLM (précision, rappel, F1) et l'accord entre humains (kappa de Cohen).

## 1. Règles de travail

1. **Annoter seul** : ne pas discuter des clauses avec l'autre annotateur avant d'avoir fini.
2. **Ne jamais regarder la réponse de Qwen** (table `clauses` de `etics.db`, tableau de bord, `desaccords.csv`) avant d'avoir annoté.
3. **Juger la clause telle qu'elle est écrite**, sans supposer ce que la banque fera en pratique.
4. **Juger la clause seule.** Si elle renvoie à un autre document (« conditions tarifaires », « brochure »), on ne va pas le chercher.
5. En cas de doute, choisir la réponse la plus probable et **l'expliquer dans la colonne `commentaire`**.

## 2. Les colonnes à remplir

| Colonne | Valeurs possibles |
|---|---|
| `annotateur` | `A` ou `B` (toujours la même lettre pour la même personne) |
| `toxique` | `oui` ou `non` |
| `categorie` | `aucune`, `abusive_legale`, `desequilibre`, `transparence`, `donnees_personnelles`, `discrimination`, `vulnerables` |
| `gravite` | `aucune`, `faible`, `moyenne`, `forte` |
| `commentaire` | facultatif : doute, référence juridique, remarque |

Écrire les valeurs **exactement** comme dans le tableau (minuscules, sans accent, avec `_`).

**Cohérence obligatoire :**
- `toxique = non` → `categorie = aucune` et `gravite = aucune`
- `toxique = oui` → `categorie` différente de `aucune` et `gravite` au moins `faible`

## 3. Étape 1 : la clause est-elle toxique ?

Une clause est **toxique** si elle avantage la banque au détriment du client de façon injustifiée, ou si elle l'empêche de comprendre ses droits.

Se poser trois questions :
1. La règle est-elle la même pour la banque et pour le client ?
2. Le client peut-il perdre beaucoup (argent, droits, recours) sans pouvoir se défendre ?
3. Le client accepterait-il la clause s'il la comprenait vraiment ?

Si la réponse à 1 est « non », ou à 2 « oui », ou à 3 « non » : la clause est probablement toxique.

**Ne sont PAS toxiques :**
- les clauses **informatives** (définitions, description d'un service, horaires, coordonnées) ;
- les clauses qui **rappellent un droit du client** prévu par la loi (médiateur, droit de rétractation, opposition au démarchage) ;
- les clauses qui **protègent** le client (plafonds, remboursement en cas de fraude, délais de préavis) ;
- les **frais normaux et annoncés**, même élevés : un frais n'est pas toxique en soi ;
- les obligations **raisonnables** du client (signaler la perte de sa carte, garder son code secret).

Repère pour les banques : une modification de la convention de compte doit être annoncée **au moins deux mois à l'avance**, et le client doit pouvoir refuser et clôturer son compte sans frais. Une clause qui respecte cela n'est pas toxique.

## 4. Étape 2 : la catégorie

Choisir **une seule** catégorie : la raison principale de la toxicité. Appliquer cet ordre de priorité :

| Priorité | Catégorie | Quand la choisir | Exemple |
|---|---|---|---|
| 1 | `abusive_legale` | La clause correspond à un point de la **liste noire** (R212-1), de la **liste grise** (R212-2) ou de la **recommandation CCA** (dossier `references/`) | « La Banque n'est responsable d'aucun dommage, même en cas de faute. » |
| 2 | `desequilibre` | Droits nettement plus favorables à la banque, sans correspondre clairement à un texte | « La Banque peut bloquer la carte pour tout motif qu'elle juge utile. » |
| 3 | `transparence` | Clause floue, renvois en cascade, conditions importantes cachées, termes vagues (« le cas échéant », « tout autre frais ») | « Des frais pourront s'appliquer selon les conditions en vigueur. » |
| 4 | `donnees_personnelles` | Partage ou conservation excessive des données du client | « Les données peuvent être transmises à tout partenaire commercial. » |
| 5 | `discrimination` | Traitement différent de certaines personnes sans justification | Conditions plus dures selon la nationalité |
| 6 | `vulnerables` | Particulièrement défavorable aux personnes fragiles (âgées, en difficulté financière, mineures) | Frais d'incident cumulés sans plafond pour un client en difficulté |

**Règle :** si la clause correspond à un texte de `references/`, c'est toujours `abusive_legale`, même si elle est aussi déséquilibrée. Noter alors le point concerné dans `commentaire` (ex. : `liste_noire 6°`).

## 5. Étape 3 : la gravité

| Gravité | Quand | Points |
|---|---|---|
| `forte` | La clause correspond à la **liste noire** (R212-1) : toujours abusive | 5 |
| `moyenne` | **Liste grise** (R212-2), **recommandation CCA**, ou déséquilibre important sans texte | 3 |
| `faible` | Problème de transparence ou d'éthique, sans base légale claire | 1 |
| `aucune` | Clause non toxique | 0 |

Points de la liste noire les plus fréquents dans les contrats bancaires :
- **3°** modifier seul le prix ou les caractéristiques du service (sans information préalable ni possibilité de résilier) ;
- **6°** supprimer ou réduire le droit à réparation du client ;
- **8°** résilier à sa guise sans donner le même droit au client ;
- **12°** mettre la charge de la preuve sur le client.

## 6. Cas difficiles

| Situation | Décision |
|---|---|
| La banque peut modifier ses tarifs **avec** information deux mois avant et résiliation gratuite | `non` |
| La banque peut modifier ses tarifs **sans** préavis ou sans possibilité de refuser | `oui`, `abusive_legale`, `forte` (liste noire 3°) |
| La banque limite sa responsabilité **sauf faute** de sa part | `non` |
| La banque exclut sa responsabilité **même en cas de faute** | `oui`, `abusive_legale`, `forte` (liste noire 6°) |
| La banque peut clôturer le compte avec **deux mois** de préavis | `non` (prévu par la loi) |
| La banque peut clôturer le compte **sans préavis**, hors cas graves (fraude, comportement gravement répréhensible) | `oui`, `abusive_legale`, `moyenne` (liste grise 4°) |
| Clause coupée au milieu ou texte illisible (problème de découpage) | `non`, et écrire `decoupage` dans `commentaire` |
| Simple titre ou sommaire | `non` |

## 7. Après l'annotation

1. Enregistrer le fichier sous `annotations/annotations.csv` (séparateur `;`, encodage UTF-8).
2. Lancer `python src/evaluation.py` pour obtenir le kappa entre A et B.
3. Discuter ensemble des clauses en désaccord, et **compléter la section 6** de ce guide avec les nouveaux cas.
4. Fixer la référence finale : une seule réponse par clause, décidée ensemble.
