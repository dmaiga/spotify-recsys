"""CF playlist-based : similarité cosinus entre playlists (test×train uniquement)."""

import numpy as np
import scipy.sparse as sp
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize


class PlaylistCF:
    """Collaborative Filtering basé sur la similarité entre playlists.

    Pour chaque requête, on calcule la similarité entre le vecteur seed (1 × n_tracks)
    et UNIQUEMENT la matrice d'entraînement (pas la matrice N×N complète).
    """

    def __init__(self, n_neighbors=20):
        self.n_neighbors       = n_neighbors
        self.train_matrix      = None  # original (pour récupérer les tracks des voisins)
        self.train_matrix_norm = None  # normalisée L2 par ligne (pour la similarité)
        self.uri_to_idx        = None
        self.idx_to_uri        = None
        self.n_tracks          = None

    def fit(self, train_matrix, uri_to_idx, idx_to_uri):
        """Normalise la matrice d'entraînement ligne par ligne."""
        self.uri_to_idx        = uri_to_idx
        self.idx_to_uri        = idx_to_uri
        self.n_tracks          = train_matrix.shape[1]
        self.train_matrix      = train_matrix.tocsr()
        self.train_matrix_norm = normalize(train_matrix, norm='l2', axis=1)

    def recommend(self, seed_tracks, n=10):
        """Trouve les voisins les plus proches et agrège leurs tracks."""
        seed_idx = [self.uri_to_idx[t] for t in seed_tracks if t in self.uri_to_idx]
        if not seed_idx:
            return []

        # Vecteur creux du seed (1, n_tracks)
        data     = np.ones(len(seed_idx), dtype=np.float32)
        seed_vec = sp.csr_matrix(
            (data, ([0] * len(seed_idx), seed_idx)),
            shape=(1, self.n_tracks)
        )

        # Similarités cosinus : seed vs. toutes les playlists d'entraînement → (1, n_train)
        sims = cosine_similarity(seed_vec, self.train_matrix_norm).ravel()

        # Top-k voisins
        k            = min(self.n_neighbors, len(sims))
        neighbor_idx = np.argsort(-sims)[:k]
        neighbor_sims = sims[neighbor_idx]

        # Agrégation pondérée des tracks des voisins (SpMV, pas de matrice dense)
        neighbor_mat  = self.train_matrix[neighbor_idx, :]      # (k, n_tracks) sparse
        track_scores  = np.asarray(neighbor_mat.T.dot(neighbor_sims)).ravel()  # (n_tracks,)

        # Masquer les tracks du seed
        seed_set = set(seed_idx)
        track_scores[list(seed_set)] = -1.0

        top_idx = np.argsort(-track_scores)
        recs = [self.idx_to_uri[i] for i in top_idx if i not in seed_set]
        return recs[:n]
