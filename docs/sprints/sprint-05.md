# Sprint 05 — Rapport + Nettoyage + Export

**Jour** : J5  
**Statut** : 🔲 À faire  
**Dépend de** : Sprints 01 à 04 terminés

---

## Objectif du sprint

Produire les deux livrables finaux demandés par le prof :
1. Rapport PDF (réponses aux 5 parties)
2. Notebook exporté en HTML ou PDF avec les résultats des commandes

---

## User stories

### US-21 · Nettoyage du notebook

- [ ] Relancer le notebook **from scratch** (`Restart & Run All`) et vérifier qu'il tourne sans erreur de A à Z
- [ ] Supprimer toutes les cellules de debug, `print()` temporaires, cellules vides résiduelles
- [ ] Vérifier que chaque graphique a sa cellule d'interprétation markdown juste en dessous
- [ ] Vérifier que `results` est bien construit au fil du notebook (pas recalculé à la fin)
- [ ] Vérifier la cohérence des variables : pas de variable utilisée avant d'être définie
- [ ] Titre du notebook en tête : "Système de recommandation Spotify — M2 Data Science 2025/2026"

### US-22 · Export du notebook

- [ ] Exporter en HTML : `jupyter nbconvert --to html notebooks/spotify_recsys.ipynb`
- [ ] Ou exporter en PDF via `--to pdf` (nécessite LaTeX installé — si échec, HTML suffit)
- [ ] Vérifier que les graphiques sont bien inclus dans l'export
- [ ] Placer l'export dans `reports/`

### US-23 · Rédaction du rapport PDF

Structure recommandée (10-15 pages max) :

#### Page de garde
Nom, prénom, M2 Data Science, date, titre

#### Partie 1 — Compréhension du problème (1-2 pages)
- Type de problème : définir "playlist continuation" comme tâche de recommandation implicite top-N
- Tableau comparatif des 4 approches (popularité, CF, content-based, séquentiel)
- Pourquoi le MPD est adapté
- Limites du dataset

#### Partie 2 — Analyse exploratoire (2-3 pages)
- Reproduire les 5 graphiques du notebook (captures d'écran ou export)
- Pour chaque graphique : description + interprétation + biais identifié

#### Partie 3 — Préparation des données (1-2 pages)
- Justifier le choix de l'échantillon (50k playlists)
- Décrire le filtrage et les seuils choisis (avec justification par les données)
- Expliquer l'encodage des IDs
- Décrire la stratégie de split (hold-out par playlist, pourquoi c'est cohérent avec la tâche)

#### Partie 4 — Modèles (3-4 pages)
Pour chaque modèle : principe, implémentation (résumé), choix techniques, limites

#### Partie 5 — Évaluation (1-2 pages)
- Définir Precision@k, Recall@k, MAP@k (formules)
- Reproduire le tableau comparatif
- Analyser les résultats : quel modèle performe le mieux, pourquoi, limites

#### Conclusion (½ page)
- Synthèse des résultats
- Perspectives (content-based avec audio features, deep learning, données plus récentes)

### US-24 · Vérification finale

- [ ] Toutes les parties de l'énoncé ont une réponse
- [ ] Le tableau comparatif est dans le rapport ET dans le notebook
- [ ] Les métriques dans le rapport correspondent exactement à celles du notebook
- [ ] Aucune référence à des outils non utilisés (pas de "nous aurions pu utiliser...")
- [ ] Noms des fichiers livrables clairs : `rapport_recsys_spotify.pdf`, `spotify_recsys.html`

---

## Checklist de livraison finale

- [ ] `notebooks/spotify_recsys.ipynb` — tourne de A à Z sans erreur
- [ ] `reports/spotify_recsys.html` (ou `.pdf`) — export du notebook avec outputs
- [ ] `reports/rapport_recsys_spotify.pdf` — rapport rédigé
- [ ] `src/` — modules Python propres et commentés en français
- [ ] `requirements.txt` — à jour

---

## Notes

- Le rapport peut reprendre directement les cellules markdown du notebook (elles ont été rédigées au fil des sprints) — pas besoin de tout réécrire
- Si l'export PDF du notebook échoue (LaTeX manquant) : l'HTML est accepté selon l'énoncé, pas de panique
- Temps estimé : 3h nettoyage + export, 3-4h rapport
