"""Modèle de référence : recommandation par popularité globale."""

import numpy as np


class PopularityBaseline:
    """Recommande les tracks les plus fréquentes dans le train set, indépendamment du seed."""

    def __init__(self):
        self.popular_tracks = []  # liste de track_uri triée par fréquence décroissante

    def fit(self, train_matrix, idx_to_uri):
        """Calcule la fréquence globale de chaque track dans la matrice d'entraînement."""
        counts     = np.asarray(train_matrix.sum(axis=0)).ravel()
        sorted_idx = np.argsort(-counts)
        self.popular_tracks = [idx_to_uri[i] for i in sorted_idx]

    def recommend(self, seed_tracks, n=10):
        """Retourne le top-N global, en excluant les tracks déjà dans le seed."""
        seed_set = set(seed_tracks)
        recs = [t for t in self.popular_tracks if t not in seed_set]
        return recs[:n]
