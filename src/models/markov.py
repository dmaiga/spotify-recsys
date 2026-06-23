"""Modèle de chaîne de Markov ordre 1 basé sur les transitions entre tracks."""

import numpy as np
import scipy.sparse as sp


class MarkovChain:
    """Recommandation séquentielle par matrice de transition track→track.

    Construit la matrice de transition creuse depuis les playlists d'entraînement
    en comptant les paires consécutives (track_i, track_{i+1}).
    Pour recommander : distribue les probabilités de transition depuis le dernier
    track connu du seed.
    """

    def __init__(self):
        self.transition_mat = None
        self.uri_to_idx     = None
        self.idx_to_uri     = None
        self.n_tracks       = None

    def fit(self, df_tracks, train_pids, uri_to_idx, idx_to_uri):
        """Construit la matrice de transition depuis les playlists d'entraînement.

        Parameters
        ----------
        df_tracks  : DataFrame avec colonnes [pid, track_uri, pos]
        train_pids : ensemble des pid d'entraînement
        """
        self.uri_to_idx = uri_to_idx
        self.idx_to_uri = idx_to_uri
        self.n_tracks   = len(uri_to_idx)

        df_train = df_tracks[df_tracks['pid'].isin(train_pids)].copy()

        rows, cols, data = [], [], []

        for _, groupe in df_train.groupby('pid'):
            tracks = groupe.sort_values('pos')['track_uri'].tolist()
            for t_from, t_to in zip(tracks[:-1], tracks[1:]):
                i = uri_to_idx.get(t_from)
                j = uri_to_idx.get(t_to)
                if i is not None and j is not None:
                    rows.append(i)
                    cols.append(j)
                    data.append(1.0)

        mat = sp.csr_matrix(
            (data, (rows, cols)),
            shape=(self.n_tracks, self.n_tracks)
        )

        # Normalisation ligne par ligne → probabilités de transition
        row_sums = np.asarray(mat.sum(axis=1)).ravel()
        row_sums[row_sums == 0] = 1.0
        self.transition_mat = sp.diags(1.0 / row_sums) @ mat

    def recommend(self, seed_tracks, n=10):
        """Retourne top-N selon les probabilités de transition depuis le dernier track."""
        seed_set = set()
        for t in seed_tracks:
            idx = self.uri_to_idx.get(t)
            if idx is not None:
                seed_set.add(idx)

        # Dernier track du seed présent dans le vocabulaire
        last_idx = None
        for t in reversed(seed_tracks):
            idx = self.uri_to_idx.get(t)
            if idx is not None:
                last_idx = idx
                break

        if last_idx is None:
            return []

        scores = np.asarray(self.transition_mat[last_idx].todense()).ravel()
        scores[list(seed_set)] = -1.0

        top_idx = np.argsort(-scores)
        recs = [self.idx_to_uri[i] for i in top_idx
                if i not in seed_set and scores[i] > 0]
        return recs[:n]
