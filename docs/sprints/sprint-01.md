# Sprint 01 — Setup + Partie 1 + Début EDA

**Jour** : J1  
**Statut** : ✅ Terminé

---

## Objectif du sprint

Avoir un environnement fonctionnel, les données chargées, et la Partie 1 (conceptuelle) rédigée.
À la fin de ce sprint, le notebook existe avec ses sections, un premier slice est chargé et exploré.

---

## User stories

### US-01 · Setup environnement
- [x] Créer l'environnement virtuel (`python -m venv .venv`)
- [x] Installer les dépendances (`pip install -r requirements.txt`)
- [x] Vérifier les imports : pandas, scipy, implicit, sklearn, matplotlib, seaborn

### US-02 · Téléchargement dataset
- [x] Télécharger les slices depuis Kaggle (`himanshuwagh/spotify-million`)
- [x] Placer les fichiers JSON dans `data/raw/`
- [x] Vérifier la structure d'un slice : `pid`, `name`, `tracks[]`, `track_uri`, `pos`

### US-03 · Squelette du notebook
- [x] Créer `notebooks/spotify_recsys.ipynb`
- [x] Créer toutes les sections (cellules markdown vides) correspondant aux Parties 1 à 5 de l'énoncé
- [x] Cellule de setup en tête : imports + `sns.set_theme()` + paramètres globaux (`K=10`, `SAMPLE_SLICES=50`)
- [x] Initialiser `results = []` dans une cellule dédiée

### US-04 · Chargement de l'échantillon
- [x] Écrire `src/data_loader.py` : fonction `load_slices(n=50)` qui charge N fichiers JSON et retourne deux DataFrames : `df_playlists` et `df_tracks`
- [x] Vérifier les colonnes attendues
- [x] Afficher `.shape` et `.head()` pour confirmation

### US-05 · Partie 1 (conceptuel — rédigé en markdown dans le notebook)
- [x] **Type de problème** : continuation de playlist = recommandation implicite, séquentielle, top-N (pas rating prediction)
- [x] **Différences** entre les 4 approches :
  - Popularité : recommande ce que tout le monde écoute, pas de personnalisation
  - Collaborative filtering : recommande selon les comportements similaires d'autres users/playlists
  - Content-based : recommande selon les attributs du contenu (audio features, genre) — **absent ici, le MPD ne contient pas ces features**
  - Sequential : tient compte de l'ordre des tracks (contexte temporel)
- [x] **Pourquoi le MPD est adapté** : volume (1M playlists, 2M tracks), signal implicite réel, diversité des playlists, tâche bien définie (continuation)
- [x] **Limites du dataset** : biais plateforme Spotify (2010-2017, utilisateurs anglophones, playlists créées activement), long-tail sévère, cold-start sur tracks/playlists rares, pas de features audio

---

## Critère de succès

- `load_slices(50)` tourne sans erreur et retourne les deux DataFrames
- Partie 1 rédigée entièrement dans le notebook
- Squelette du notebook complet avec toutes les sections
- `results = []` initialisé

---

## Notes techniques

- Si le download Kaggle est lent, commencer avec 5 slices pour le setup, étendre à 50 après
- Structure JSON attendue par slice :
  ```json
  {
    "playlists": [
      {
        "pid": 0,
        "name": "...",
        "num_tracks": 52,
        "tracks": [
          { "track_uri": "spotify:track:xxx", "artist_name": "...", "track_name": "...", "pos": 0 }
        ]
      }
    ]
  }
  ```
- Si la structure réelle diffère → adapter `data_loader.py` avant d'aller plus loin
