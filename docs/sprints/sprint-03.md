# Sprint 03 — Harnais métriques + Baseline + CF item-based + CF playlist-based

**Jour** : J3  
**Statut** : ✅ Terminé  
**Dépend de** : Sprint 02 terminé (train_matrix, test_seeds, test_ground_truth disponibles)

---

## Objectif du sprint

Avoir le harnais d'évaluation fonctionnel + 3 modèles entraînés et évalués (baseline, CF item, CF playlist).
Chaque modèle est évalué dès qu'il est prêt et son résultat est ajouté à `results`.

---

## User stories

### US-13 · Harnais d'évaluation (PRIORITÉ ABSOLUE — coder en premier)

Écrire dans `src/evaluation.py` :

```python
def precision_at_k(recommended, ground_truth, k):
    """Proportion des k recommandations qui sont dans la vérité."""

def recall_at_k(recommended, ground_truth, k):
    """Proportion de la vérité couverte par les k recommandations."""

def average_precision_at_k(recommended, ground_truth, k):
    """AP@k pour une seule playlist."""

def evaluate_model(recommend_fn, test_seeds, test_ground_truth, k=10):
    """
    Évalue un modèle sur tout le test set.
    recommend_fn : callable(seed_tracks: list[str]) -> list[str] (ranked)
    Retourne : dict avec precision@k, recall@k, map@k moyennés
    """
```

- [x] Écrire les 4 fonctions
- [x] Tester sur un exemple jouet (seed connu, vérité connue, recommandations simulées)
- [x] Importer dans le notebook, vérifier que ça tourne

### US-14 · Baseline popularité

- [x] Écrire `src/models/baseline.py`
- [x] Compter la fréquence globale de chaque `track_uri` dans le train set (sur la matrice CSR : sommer les colonnes)
- [x] `recommend(seed_tracks, n=10)` : retourner le top-N global, filtré des tracks déjà dans le seed
- [x] Évaluer avec `evaluate_model`
- [x] `results.append({"model": "Baseline Popularité", ...})`
- [x] **Interprétation** : la baseline ne tient pas compte du seed, elle recommande les mêmes tracks à tout le monde — c'est la borne inférieure attendue

### US-15 · CF item-based

- [x] Écrire `src/models/item_cf.py`
- [x] À partir de la matrice CSR, calculer la cosine similarity entre les tracks du seed et tous les autres tracks
  ```python
  # seed_matrix : sous-matrice CSR des tracks du seed (shape: n_seed_tracks × n_playlists)
  # item_matrix : matrice complète transposée (shape: n_tracks × n_playlists)
  from sklearn.metrics.pairwise import cosine_similarity
  scores = cosine_similarity(seed_matrix, item_matrix)  # (n_seed, n_tracks)
  track_scores = scores.mean(axis=0)  # agréger sur le seed
  ```
- [x] `recommend(seed_tracks, n=10)` : scorer tous les tracks, filtrer le seed, retourner top-N
- [x] Évaluer avec `evaluate_model`
- [x] `results.append({"model": "CF Item-Based", ...})`
- [x] **Interprétation** : compare les profils de co-occurrence des tracks ; recommande des tracks souvent présents dans les mêmes playlists que ceux du seed

### US-16 · CF playlist-based

- [x] Écrire `src/models/playlist_cf.py`
- [x] Représenter la playlist de test comme un vecteur creux (1 pour chaque track du seed)
- [x] Calculer la similarité **uniquement entre les playlists de test et la matrice d'entraînement** (jamais N×N) :
  ```python
  # test_vector : shape (1, n_tracks) — vecteur du seed
  # train_matrix : shape (n_train_playlists, n_tracks)
  sims = cosine_similarity(test_vector, train_matrix)  # (1, n_train)
  ```
- [x] Identifier les k playlists d'entraînement les plus proches (k=20 voisins)
- [x] Agréger les tracks de ces k voisins (pondérés par leur similarité), filtrer le seed, retourner top-N
- [x] Évaluer avec `evaluate_model`
- [x] `results.append({"model": "CF Playlist-Based", ...})`
- [x] **Interprétation** : raisonne par analogie de playlists ; si deux playlists partagent beaucoup de tracks, elles partagent probablement aussi d'autres tracks similaires

---

## Critère de succès

- `evaluate_model` testé et validé sur un exemple jouet
- 3 entrées dans `results` avec `precision@10`, `recall@10`, `map@10`
- Interprétation rédigée pour chaque modèle dans le notebook
- Aucune matrice dense matérialisée inutilement

---

## Notes techniques

- Si CF item-based est lent sur 100k tracks : calculer les scores uniquement pour les tracks candidats (tracks vus dans au moins une playlist similaire), pas tous les 100k
- Si CF playlist-based est lent : vérifier que `test_vector` est bien sparse (`csr_matrix`) avant `cosine_similarity` — sklearn le supporte
- Nombre de voisins k=20 pour CF playlist-based est un choix raisonnable, pas besoin de le tuner
