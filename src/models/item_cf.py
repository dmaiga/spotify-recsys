"""CF item-based : similarité cosinus entre tracks via co-occurrences en playlists."""

import numpy as np
from sklearn.preprocessing import normalize


class ItemCF:
    """Collaborative Filtering basé sur la similarité entre items (tracks).

    Stratégie : pré-normaliser la matrice item×playlist, puis pour chaque seed,
    calculer un vecteur moyen et le projeter sur tous les items via un produit
    matrice-vecteur creux (SpMV) — O(nnz) par requête.
    """

    def __init__(self):
        self.item_mat_norm = None  # (n_tracks, n_train_playlists) sparse normalisée L2
        self.uri_to_idx    = None
        self.idx_to_uri    = None
        self.n_tracks      = None

    def fit(self, train_matrix, uri_to_idx, idx_to_uri):
        """Pré-calcule et normalise la matrice transposée item×playlist."""
        self.uri_to_idx  = uri_to_idx
        self.idx_to_uri  = idx_to_uri
        self.n_tracks    = train_matrix.shape[1]
        item_mat         = train_matrix.T.tocsr()  # (n_tracks, n_train_playlists)
        self.item_mat_norm = normalize(item_mat, norm='l2', axis=1)

    def recommend(self, seed_tracks, n=10):
        """Score tous les items par similarité cosinus moyenne avec le seed."""
        seed_idx = [self.uri_to_idx[t] for t in seed_tracks if t in self.uri_to_idx]
        if not seed_idx:
            return []

        # Vecteur moyen du seed dans l'espace playlist (dense)
        seed_mat  = self.item_mat_norm[seed_idx]  # (k, n_pl) sparse
        avg_seed  = np.asarray(seed_mat.mean(axis=0))  # (1, n_pl) dense

        # Produit matrice-vecteur creux → scores de tous les items
        scores = np.asarray(self.item_mat_norm @ avg_seed.T).ravel()  # (n_tracks,)

        # Masquer les tracks du seed
        seed_set = set(seed_idx)
        scores[list(seed_set)] = -1.0

        top_idx = np.argsort(-scores)
        recs = [self.idx_to_uri[i] for i in top_idx if i not in seed_set]
        return recs[:n]
