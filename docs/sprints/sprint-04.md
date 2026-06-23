# Sprint 04 — SVD/ALS + Tableau comparatif + (Bonus Markov)

**Jour** : J4  
**Statut** : 🔲 À faire  
**Dépend de** : Sprint 03 terminé (results contient 3 entrées, harnais fonctionnel)

---

## Objectif du sprint

Avoir le 4ème modèle (ALS) entraîné et évalué, le tableau comparatif final, et si le temps le permet, le bonus Markov Chain.
À la fin de ce sprint, la Partie 4 et la Partie 5 de l'énoncé sont complètes.

---

## User stories

### US-17 · SVD/ALS avec `implicit`

- [ ] Écrire `src/models/als_model.py`
- [ ] Entraîner le modèle :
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
- [ ] Pour recommander à partir d'un seed :
  - Construire un vecteur utilisateur en agrégeant les facteurs des tracks du seed
  - Ou utiliser `model.recommend()` en passant le vecteur du seed comme "user"
- [ ] `recommend(seed_tracks, n=10)` : retourner top-N tracks non vus
- [ ] Évaluer avec `evaluate_model`
- [ ] `results.append({"model": "ALS (implicit)", ...})`
- [ ] **Interprétation** : ALS apprend des facteurs latents qui capturent des thématiques implicites (genre, ambiance) sans que ces thématiques soient explicitement définies

### US-18 · Justification des hyperparamètres (cellule markdown)

Rédiger dans le notebook :

> "Les hyperparamètres ALS ont été fixés à `factors=50`, `regularization=0.01`, `iterations=15` sans tuning. L'objectif de ce projet est de comparer des familles d'approches de recommandation, pas d'optimiser finement un seul modèle. Un grid search sur ALS aurait consommé un temps disproportionné au regard de l'apport pédagogique."

### US-19 · Tableau comparatif (Partie 5)

- [ ] `pd.DataFrame(results)` avec colonnes : `model`, `precision@10`, `recall@10`, `map@10`
- [ ] Trier par `map@10` décroissant
- [ ] Bar chart comparatif (une barre par modèle, par métrique)
- [ ] **Analyse rédigée** :
  - Quel modèle performe le mieux et pourquoi (selon toi)
  - Où la baseline échoue (pas de personnalisation)
  - Différence CF item vs CF playlist (vision track vs vision playlist)
  - ALS vs CF (facteurs latents vs similarité directe)
  - Limites générales : cold start, dépendance au volume de données

### US-20 · (BONUS) Markov Chain ordre 1

> **Ne commencer qu'si US-17, 18, 19 sont terminés et qu'il reste du temps.**

- [ ] Pour chaque paire de tracks consécutifs dans les playlists d'entraînement, compter les transitions `track_A → track_B`
- [ ] Construire une matrice de transition sparse (track×track)
- [ ] `recommend(seed_tracks, n=10)` : partir du dernier track du seed, suivre les transitions les plus probables
- [ ] Évaluer avec `evaluate_model`
- [ ] `results.append({"model": "Markov Chain (ordre 1)", ...})`
- [ ] Régénérer le tableau comparatif avec le 5ème modèle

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
