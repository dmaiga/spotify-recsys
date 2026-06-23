# Sprint 02 — EDA Complète + Préparation des données

**Jour** : J2  
**Statut** : 🔲 À faire  
**Dépend de** : Sprint 01 terminé (DataFrames chargés)

---

## Objectif du sprint

Avoir tous les graphiques EDA commentés (Partie 2) et la matrice playlist×track construite, filtrée, encodée et splitée (Partie 3).
À la fin de ce sprint, on peut passer directement aux modèles.

---

## User stories

### US-06 · Distribution du nombre de tracks par playlist
- [ ] Histogramme de `num_tracks` par playlist
- [ ] Calculer : moyenne, médiane, percentile 95
- [ ] **Interprétation** : identifier les playlists très courtes (candidats au filtrage) et les outliers

### US-07 · Artistes les plus fréquents
- [ ] Bar chart top 20 artistes par nombre d'apparitions dans le corpus
- [ ] **Interprétation** : identifier la concentration sur quelques artistes, biais pop/mainstream

### US-08 · Longue traîne des tracks
- [ ] Trier les tracks par fréquence décroissante, tracer la courbe cumulative
- [ ] Calculer : % de tracks couverts par le top 1000 / top 10 000
- [ ] **Interprétation** : visualiser que la majorité des écoutes se concentre sur une minorité de tracks → justifie la baseline popularité et le filtrage des tracks rares

### US-09 · Sparsité playlist×track
- [ ] Calculer `sparsity = 1 - nnz / (n_playlists * n_tracks)` sur l'échantillon brut (avant filtrage)
- [ ] **Interprétation rédigée** : "La matrice présente une sparsité de XX%. La grande majorité des playlists ne contient qu'une infime fraction du catalogue total. Cette caractéristique est typique des systèmes de recommandation par feedback implicite et justifie l'usage de matrices creuses (scipy.sparse) et d'algorithmes adaptés (ALS)."

### US-10 · Analyse des titres de playlists
- [ ] Extraire les mots les plus fréquents dans les noms de playlists (après stopwords)
- [ ] Optionnel : nuage de mots ou simple bar chart
- [ ] **Interprétation** : catégories thématiques (workout, chill, rap, etc.), diversité ou biais thématique

### US-11 · Construction matrice CSR
- [ ] `track_counts.describe()` → choisir le seuil de filtrage des tracks rares (partir de < 3, ajuster si nécessaire)
- [ ] Filtrer les playlists < 5 tracks
- [ ] Filtrer les tracks présents dans < seuil playlists
- [ ] Encoder : `pd.factorize` sur `pid` → `playlist_idx`, sur `track_uri` → `track_idx`
- [ ] Sauvegarder les mappings inverses : `idx_to_pid`, `idx_to_uri`
- [ ] Construire `scipy.sparse.csr_matrix(data=ones, row=playlist_idx, col=track_idx)`
- [ ] Recalculer et afficher la sparsité post-filtrage
- [ ] Sauvegarder la matrice : `scipy.sparse.save_npz('data/processed/interaction_matrix.npz', matrix)`

### US-12 · Split train/test
- [ ] Sélectionner ~10% des playlists comme test set (aléatoire avec seed fixé)
- [ ] Pour chaque playlist de test : seed = tracks triés par `pos`, garder les 80% premiers comme seed, les 20% derniers comme vérité ground truth
- [ ] Les playlists de test sont retirées de la matrice d'entraînement (on ne les voit pas pendant l'entraînement)
- [ ] Sauvegarder : `train_matrix`, `test_seeds`, `test_ground_truth`

---

## Critère de succès

- 5 graphiques produits, chacun suivi d'une cellule d'interprétation
- Sparsité calculée avant et après filtrage
- `train_matrix` en CSR, dimensions affichées
- `test_seeds` et `test_ground_truth` disponibles comme listes de listes de `track_uri`
- Fichiers `.npz` sauvegardés dans `data/processed/`

---

## Notes techniques

- Ne jamais appeler `.toarray()` sur la matrice complète — uniquement sur des sous-matrices pour debug
- Si la matrice post-filtrage dépasse 200k tracks → augmenter le seuil de filtrage d'un cran
- Seed fixé partout : `RANDOM_SEED = 42`
- Ratio test : si 50k playlists → 5000 playlists de test, suffisant pour des métriques stables
