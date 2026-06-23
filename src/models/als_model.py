"""ALS (Alternating Least Squares) via la librairie implicit."""

import numpy as np
import implicit


class ALSModel:
    """Factorisation matricielle implicite avec ALS.

    Hyperparamètres fixés sans tuning : factors=50, regularization=0.01, iterations=15.
    La recommandation pour un seed inconnu utilise la moyenne des vecteurs latents
    des tracks du seed (fold-in simplifié).
    """

    def __init__(self, factors=50, regularization=0.01, iterations=15, random_state=42):
        self.factors        = factors
        self.regularization = regularization
        self.iterations     = iterations
        self.random_state   = random_state
        self.model          = None
        self.item_factors   = None
        self.uri_to_idx     = None
        self.idx_to_uri     = None
        self.n_tracks       = None

    def fit(self, train_matrix, uri_to_idx, idx_to_uri):
        """Entraîne ALS sur la matrice item×playlist (transposée de train_matrix)."""
        self.uri_to_idx = uri_to_idx
        self.idx_to_uri = idx_to_uri
        self.n_tracks   = train_matrix.shape[1]

        self.model = implicit.als.AlternatingLeastSquares(
            factors=self.factors,
            regularization=self.regularization,
            iterations=self.iterations,
            random_state=self.random_state,
        )
        # implicit attend la matrice item×user (ici : track×playlist)
        self.model.fit(train_matrix.T)

        # Après fit(train_matrix.T) : user_factors = facteurs des LIGNES = tracks
        #                             item_factors = facteurs des COLONNES = playlists
        self.item_factors = np.array(self.model.user_factors)  # (n_tracks, n_factors)

    def recommend(self, seed_tracks, n=10):
        """Retourne top-N tracks par score de facteurs latents, seed exclu."""
        seed_idx = [self.uri_to_idx[t] for t in seed_tracks if t in self.uri_to_idx]
        if not seed_idx:
            return []

        # Vecteur utilisateur = moyenne des facteurs latents des tracks du seed
        user_vec = self.item_factors[seed_idx].mean(axis=0)  # (n_factors,)

        # Score de chaque track = produit scalaire avec le vecteur utilisateur
        scores = self.item_factors @ user_vec  # (n_tracks,)

        seed_set = set(seed_idx)
        scores[list(seed_set)] = -np.inf

        top_idx = np.argsort(-scores)
        recs = [self.idx_to_uri[i] for i in top_idx if i not in seed_set]
        return recs[:n]
