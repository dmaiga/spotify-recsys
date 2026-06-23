# Spotify Playlist Recommendation System

> **Projet académique — M2 Data Science 2025/2026**  
> Système de recommandation de playlists musicales par filtrage collaboratif, factorisation matricielle et modélisation séquentielle — sur le Million Playlist Dataset de Spotify.

---

## Résultats en un coup d'œil

| Rang | Modèle | Precision@10 | Recall@10 | MAP@10 |
|:---:|---|:---:|:---:|:---:|
| 🥇 | CF Item-Based | 6,26 % | 6,78 % | **4,35 %** |
| 🥈 | CF Playlist-Based | 6,05 % | 6,33 % | 4,11 % |
| 🥉 | Markov Chain (ordre 1) | 4,33 % | 4,33 % | 3,23 % |
| 4 | ALS (implicit) | 4,31 % | 4,05 % | 2,31 % |
| 5 | Baseline Popularité | 0,95 % | 0,75 % | 0,41 % |

*Évaluation sur 4 915 playlists de test — 50 000 playlists d'entraînement — K = 10*

---

## Contexte

Ce projet est réalisé dans le cadre du cours de **systèmes de recommandation** en M2 Data Science. L'objectif est d'implémenter, comparer et analyser plusieurs familles d'approches sur la tâche de **continuation de playlist** : à partir d'une playlist partielle (seed), recommander les 10 tracks les plus pertinentes pour la compléter.

La tâche s'inscrit dans le cadre du [RecSys Challenge 2018](https://www.recsyschallenge.com/2018/) organisé par Spotify et l'ACM, qui a standardisé ce problème sur le Million Playlist Dataset.

---

## Dataset

**Source** : [Million Playlist Dataset (MPD)](https://www.kaggle.com/datasets/himanshuwagh/spotify-million) — Kaggle (`himanshuwagh/spotify-million`)

| Propriété | Valeur |
|---|---|
| Playlists totales (MPD complet) | 1 000 000 |
| Tracks uniques (MPD complet) | ~2 200 000 |
| Interactions totales (MPD complet) | ~66 000 000 |
| **Échantillon utilisé** | **50 000 playlists (50 slices)** |
| Tracks uniques (après filtrage) | ~128 000 |
| Interactions (après filtrage) | ~2 600 000 |
| Sparsité de la matrice | > 99,9 % |

Le dataset est composé de fichiers JSON par tranches de 1 000 playlists. Chaque playlist contient ses tracks avec leur position (`pos`), l'URI Spotify, le nom de l'artiste et de l'album.

---

## Architecture du projet

```
spotify-recsys/
│
├── notebooks/
│   └── spotify_recsys.ipynb        # Notebook principal — seul livrable de code
│
├── src/                            # Modules Python réutilisables
│   ├── data_loader.py              # Chargement des slices JSON du MPD
│   ├── evaluation.py               # Harnais de métriques (Precision, Recall, MAP)
│   └── models/
│       ├── baseline.py             # Recommandation par popularité
│       ├── item_cf.py              # Filtrage collaboratif item-based (SpMV)
│       ├── playlist_cf.py          # Filtrage collaboratif playlist-based (kNN)
│       ├── als_model.py            # ALS implicite via la librairie `implicit`
│       └── markov.py               # Chaîne de Markov ordre 1 (séquentiel)
│
├── data/
│   ├── raw/                        # Slices JSON Kaggle (non versionnés)
│   └── processed/                  # Matrices .npz et split .pkl (non versionnés)
│
├── reports/
│   ├── spotify_recsys.html         # Notebook exporté avec outputs
│   ├── rapport_recsys_spotify.pdf  # Rapport académique (non versionné)
│   └── generate_rapport.py        # Script de génération du rapport PDF
│
├── docs/sprints/                   # Suivi des sprints de développement
│   ├── sprint-01.md                # Setup + Partie 1 conceptuelle
│   ├── sprint-02.md                # EDA + préparation données
│   ├── sprint-03.md                # Harnais + Baseline + CF item + CF playlist
│   ├── sprint-04.md                # ALS + Markov Chain + tableau comparatif
│   └── sprint-05.md                # Nettoyage + export HTML + rapport PDF
│
├── requirements.txt
└── README.md
```

---

## Modèles implémentés

### 1. Baseline — Popularité

**Principe** : trier toutes les tracks par fréquence d'apparition dans les playlists d'entraînement et recommander les K plus populaires (hors seed).

- Aucune personnalisation — identique pour toutes les playlists
- Sert de borne inférieure de référence
- Implémentation O(1) à l'inférence

```python
from src.models.baseline import PopularityBaseline

model = PopularityBaseline()
model.fit(train_matrix, idx_to_uri)
recs = model.recommend(seed_tracks, n=10)
```

---

### 2. CF Item-Based

**Principe** : représenter chaque track par son vecteur de co-occurrence en playlists, normaliser en L2, puis scorer les candidats par produit matrice-vecteur creux (SpMV).

- Pré-normalisation unique en phase de fit → O(nnz) par requête à l'inférence
- Vecteur seed = moyenne des vecteurs des tracks du seed
- Évite la construction d'une matrice de similarité track×track (128k × 128k impossible en mémoire)

```python
from src.models.item_cf import ItemCF

model = ItemCF()
model.fit(train_matrix, uri_to_idx, idx_to_uri)
recs = model.recommend(seed_tracks, n=10)
```

---

### 3. CF Playlist-Based

**Principe** : représenter le seed comme un vecteur binaire sparse, calculer sa similarité cosinus avec toutes les playlists d'entraînement (test×train uniquement, jamais N×N), sélectionner les 20 voisins les plus proches et agréger leurs tracks avec pondération par similarité.

- Contrainte test×train : scalable même à grande échelle
- Agrégation vectorielle via `neighbor_mat.T.dot(neighbor_sims)` (domaine creux)

```python
from src.models.playlist_cf import PlaylistCF

model = PlaylistCF(n_neighbors=20)
model.fit(train_matrix, uri_to_idx, idx_to_uri)
recs = model.recommend(seed_tracks, n=10)
```

---

### 4. ALS — Alternating Least Squares

**Principe** : factorisation matricielle implicite via la librairie [`implicit`](https://github.com/benfred/implicit). La matrice playlist×track est transposée (implicit attend item×user) et décomposée en vecteurs latents de dimension 50.

- **Hyperparamètres** : `factors=50`, `regularization=0.01`, `iterations=15` (fixés, sans tuning — objectif comparatif)
- **Cold-start** : vecteur utilisateur = moyenne des facteurs latents des tracks du seed (fold-in simplifié)
- Après `model.fit(train_matrix.T)` : `user_factors` contient les facteurs des tracks (lignes de l'entrée transposée)

```python
from src.models.als_model import ALSModel

model = ALSModel(factors=50, regularization=0.01, iterations=15)
model.fit(train_matrix, uri_to_idx, idx_to_uri)
recs = model.recommend(seed_tracks, n=10)
```

---

### 5. Chaîne de Markov (ordre 1) — Bonus

**Principe** : construire une matrice de transition sparse track×track en comptant les paires consécutives (track_i → track_{i+1}) dans les playlists d'entraînement. Normaliser par ligne pour obtenir des probabilités. À l'inférence, partir du dernier track du seed et suivre les transitions les plus probables.

- Seul modèle exploitant l'**ordre séquentiel** des playlists
- Matrice de transition creuse : évite le stockage 128k×128k dense

```python
from src.models.markov import MarkovChain

model = MarkovChain()
model.fit(df_tracks, train_pids, uri_to_idx, idx_to_uri)
recs = model.recommend(seed_tracks, n=10)
```

---

## Métriques d'évaluation

Trois métriques de **ranking** calculées à K = 10 sur l'ensemble des playlists de test.

**Precision@K** — fraction des K recommandations présentes dans la vérité terrain :

```
Precision@K = |{recs pertinentes} ∩ top-K| / K
```

**Recall@K** — fraction de la vérité terrain couverte par le top-K :

```
Recall@K = |{recs pertinentes} ∩ top-K| / |vérité terrain|
```

**MAP@K** (Mean Average Precision) — moyenne des précisions cumulées aux positions des hits ; pénalise les hits tardifs et récompense les listes bien ordonnées :

```
MAP@K = (1/|Q|) * Σ_q [ Σ_{k=1}^{K} Precision@k * 1[hit à k] / min(|GT_q|, K) ]
```

**Stratégie de split** : hold-out 90/10 au niveau des playlists (`random.seed=42`). Pour chaque playlist de test, les 80 % premiers tracks (triés par `pos`) constituent le seed, les 20 % restants la vérité terrain.

---

## Analyse des résultats

### Pourquoi CF item-based gagne ?

Le CF item-based exploite directement les **co-occurrences de tracks** : deux tracks souvent présentes ensemble dans les mêmes playlists partagent un contexte thématique fort. Le signal est précis (niveau track individuelle) et dense (le filtrage MIN_TRACK_COUNT = 3 élimine les tracks rares qui produiraient des vecteurs creux peu fiables).

### Pourquoi ALS sous-performe les CF directs ici ?

Résultat contre-intuitif mais explicable par trois facteurs cumulés : (1) 50 000 playlists est insuffisant pour que la factorisation exprime son potentiel — ALS converge mieux sur des millions d'interactions ; (2) les hyperparamètres n'ont pas été optimisés (pas de grid search) ; (3) le fold-in simplifié (moyenne des facteurs latents) est une approximation grossière de l'inférence ALS rigoureuse. Sur le MPD complet, ALS surpasse systématiquement les CF classiques.

### Le signal séquentiel de Markov

La chaîne de Markov obtient un MAP@10 de 3,23 % malgré une **sparsité extrême des transitions** (la majorité des paires track_i → track_{i+1} n'apparaissent qu'une seule fois). C'est un signal complémentaire aux CF : elle capture la cohérence de succession entre tracks, que les approches basées sur co-occurrence ignorent totalement. Un modèle d'ordre 2 ou un lissage de Laplace améliorerait ce résultat.

### La valeur de la personnalisation

L'écart Baseline → CF item-based (×10 en MAP@10 : 0,41 % vs 4,35 %) quantifie précisément ce que la personnalisation apporte. La baseline recommande Drake et Rihanna à toutes les playlists — y compris les playlists de musique classique.

---

## Installation et reproduction

### Prérequis

- Python 3.10+
- Dataset MPD disponible sur [Kaggle](https://www.kaggle.com/datasets/himanshuwagh/spotify-million)

### Setup

```bash
git clone https://github.com/dmaiga/spotify-recsys.git
cd spotify-recsys

# Avec uv (recommandé)
uv sync

# Ou avec pip
pip install -r requirements.txt
```

### Données

Télécharger le dataset Kaggle et placer les fichiers dans :

```
data/raw/archive/data/mpd.slice.*.json
```

### Exécuter le notebook

```bash
# Lancer Jupyter
jupyter notebook notebooks/spotify_recsys.ipynb

# Ou re-générer l'export HTML complet (exécution + export)
jupyter nbconvert --to html --execute notebooks/spotify_recsys.ipynb --output-dir reports/
```

> **Note** : le fichier `data/processed/results_cache.pkl` contient les résultats d'évaluation précalculés. Sans ce fichier, le notebook les recalcule automatiquement (~40 min pour ALS + Markov).

### Générer le rapport PDF

```bash
python reports/generate_rapport.py
```

---

## Stack technique

| Catégorie | Librairies |
|---|---|
| Données | `pandas`, `numpy` |
| Matrices creuses | `scipy.sparse` (CSR) |
| Similarité & normalisation | `scikit-learn` |
| Factorisation matricielle | `implicit` (ALS implicite) |
| Visualisation | `matplotlib`, `seaborn` |
| Notebook | `jupyter`, `ipykernel` |
| Rapport PDF | `fpdf2` |

---

## Limites et perspectives

### Limites actuelles

- **Cold-start** : les modèles CF échouent sur les tracks absentes du train set — problème structurel inhérent au filtrage collaboratif.
- **Volume** : 50 000 playlists est un sous-échantillon. ALS notamment améliore significativement ses performances à plus grande échelle.
- **Métriques binaires** : Precision/Recall ne distinguent pas un hit très pertinent d'un hit moyen. NDCG serait plus discriminant.
- **Diversité non mesurée** : le biais de popularité des CF (sur-recommandation des artistes dominants) n'est pas quantifié.

### Pistes d'amélioration

- **Hybride CF + Content-based** : récupérer les features audio via l'API Spotify (tempo, énergie, tonalité, genre) pour compléter le signal implicite.
- **ALS à grande échelle** : entraîner sur le MPD complet (1M playlists) avec grid search sur `factors` ∈ [50, 100, 200].
- **Modèles séquentiels profonds** : BERT4Rec ou SASRec pour capturer finement l'ordre et le contexte long des playlists.
- **Markov ordre 2** : intégrer les deux derniers tracks du seed pour réduire la sparsité des transitions.

---

## Structure des sprints

| Sprint | Contenu | Commit |
|---|---|---|
| [01](docs/sprints/sprint-01.md) | Setup environnement, structure projet, Partie 1 conceptuelle | `b6a8026` |
| [02](docs/sprints/sprint-02.md) | EDA (5 analyses), matrice CSR, split hold-out 90/10 | `2b56677` |
| [03](docs/sprints/sprint-03.md) | Harnais métriques, Baseline, CF Item-Based (SpMV), CF Playlist-Based | `fbf277c` |
| [04](docs/sprints/sprint-04.md) | ALS (fold-in), Markov Chain, tableau comparatif final | `df5b688` |
| [05](docs/sprints/sprint-05.md) | Nettoyage, cache évaluation, export HTML, rapport PDF | `e25567d` |

---

## Auteur

**Mahamane Daouda Maiga**  
Assistant Data & Informatique — Antarès SARL, Bamako, Mali  
M2 Data Science — 2025/2026

[![GitHub](https://img.shields.io/badge/GitHub-dmaiga-181717?logo=github)](https://github.com/dmaiga)

---

## Licence

Projet académique — usage éducatif.  
Le Million Playlist Dataset est soumis aux [conditions d'utilisation de Spotify Research](https://research.atspotify.com/datasets/).
