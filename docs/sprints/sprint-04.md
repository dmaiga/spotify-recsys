# Sprint 04 — SVD/ALS + Tableau comparatif + (Bonus Markov)

**Jour** : J4  
**Statut** : ✅ Terminé  
**Dépend de** : Sprint 03 terminé (results contient 3 entrées, harnais fonctionnel)

---

## Objectif du sprint

Avoir le 4ème modèle (ALS) entraîné et évalué, le tableau comparatif final, et si le temps le permet, le bonus Markov Chain.
À la fin de ce sprint, la Partie 4 et la Partie 5 de l'énoncé sont complètes.

---

## User stories

### US-17 · SVD/ALS avec `implicit`

- [x] Écrire `src/models/als_model.py`
- [x] Entraîner le modèle :
  ```python
  import implicit
  model = implicit.als.AlternatingLeastSquares(
      factors=50,
      regularization=0.01,
      iterations=15,
      random_state=42
  )
  # implicit attend la matrice item×user (transposée)
  model.fit(train_matrix.T)
  ```
- [x] Pour recommander à partir d'un seed :
  - Construire un vecteur utilisateur en agrégeant les facteurs des tracks du seed (fold-in)
- [x] `recommend(seed_tracks, n=10)` : retourner top-N tracks non vus
- [x] Évaluer avec `evaluate_model` → Precision@10=0.0431, Recall@10=0.0405, MAP@10=0.0231
- [x] `results.append({"model": "ALS (implicit)", ...})`
- [x] **Interprétation** : ALS apprend des facteurs latents qui capturent des thématiques implicites (genre, ambiance) sans que ces thématiques soient explicitement définies

### US-18 · Justification des hyperparamètres (cellule markdown)

- [x] Rédiger dans le notebook la justification du non-tuning (ajout pedagogique > optimisation)

### US-19 · Tableau comparatif (Partie 5)

- [x] `pd.DataFrame(results)` avec colonnes : `model`, `precision@10`, `recall@10`, `map@10`
- [x] Trier par `map@10` décroissant
- [x] Bar chart comparatif (une barre par modèle, par métrique)
- [x] **Analyse rédigée** (>10 lignes) :
  - CF item-based = meilleur (MAP@10=4,35 %)
  - Baseline échoue : recommande la même chose à tous
  - CF item vs playlist : signal plus précis au niveau track
  - ALS sous-performe sur 50k playlists sans tuning
  - Markov exploite la séquentialité mais souffre de sparsité des transitions
  - Limites : cold start, volume, diversité non mesurée

### US-20 · (BONUS) Markov Chain ordre 1

- [x] Écrire `src/models/markov.py` : matrice de transition creuse track×track
- [x] `recommend(seed_tracks, n=10)` : transitions depuis le dernier track du seed
- [x] Évaluer avec `evaluate_model` → Precision@10=0.0433, Recall@10=0.0433, MAP@10=0.0323
- [x] `results.append({"model": "Markov Chain (ordre 1)", ...})`
- [x] Tableau comparatif régénéré avec 5 modèles

---

## Critère de succès minimum (sans bonus)

- ALS entraîné et évalué
- `results` contient 4 entrées
- Tableau comparatif `pd.DataFrame(results)` produit et affiché
- Bar chart comparatif
- Analyse rédigée d'au moins 10 lignes dans le notebook

## Critère de succès avec bonus

- 5 entrées dans `results` (Markov inclus)
- Interprétation spécifique de Markov : "capture la séquentialité mais souffre de sparsité extrême des transitions pour les tracks rares"

---

## Notes techniques

- `implicit` attend la matrice au format **item×user** (transposée) — ne pas oublier `.T`
- Pour la recommandation ALS à partir d'un seed :
  ```python
  # Récupérer les indices des tracks du seed
  seed_indices = [track_to_idx[uri] for uri in seed_tracks if uri in track_to_idx]
  # Construire un vecteur sparse de la playlist de test
  user_items = sparse.csr_matrix((np.ones(len(seed_indices)), ([0]*len(seed_indices), seed_indices)), shape=(1, n_tracks))
  # Recommander
  ids, scores = model.recommend(0, user_items, N=10, filter_already_liked_items=True)
  ```
- Markov : la matrice de transition peut être très sparse — utiliser `csr_matrix` également
