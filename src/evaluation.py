"""Harnais d'évaluation commun à tous les modèles (Precision@K, Recall@K, MAP@K)."""

import numpy as np


def precision_at_k(recommended, ground_truth, k):
    """Proportion des k recommandations qui appartiennent à la vérité terrain."""
    if k == 0:
        return 0.0
    recs   = recommended[:k]
    gt_set = set(ground_truth)
    return sum(1 for r in recs if r in gt_set) / k


def recall_at_k(recommended, ground_truth, k):
    """Proportion de la vérité terrain couverte par les k premières recommandations."""
    gt_set = set(ground_truth)
    if not gt_set:
        return 0.0
    recs = recommended[:k]
    return sum(1 for r in recs if r in gt_set) / len(gt_set)


def average_precision_at_k(recommended, ground_truth, k):
    """Average Precision @K pour une seule requête."""
    gt_set = set(ground_truth)
    if not gt_set:
        return 0.0
    hits      = 0
    sum_prec  = 0.0
    for i, r in enumerate(recommended[:k]):
        if r in gt_set:
            hits     += 1
            sum_prec += hits / (i + 1)
    return sum_prec / min(len(gt_set), k)


def evaluate_model(recommend_fn, test_seeds, test_ground_truth, k=10):
    """Évalue un modèle sur l'ensemble du jeu de test.

    Parameters
    ----------
    recommend_fn : callable
        Prend une liste de track_uri (seed) et retourne une liste classée de track_uri.
    test_seeds : dict  {pid -> list[track_uri]}
    test_ground_truth : dict  {pid -> list[track_uri]}
    k : int

    Returns
    -------
    dict avec precision@k, recall@k, map@k (moyennes sur toutes les requêtes valides)
    """
    valid_pids = [pid for pid in test_seeds if test_ground_truth.get(pid)]

    precisions, recalls, aps = [], [], []

    for pid in valid_pids:
        recs = recommend_fn(test_seeds[pid])
        gt   = test_ground_truth[pid]
        precisions.append(precision_at_k(recs, gt, k))
        recalls.append(recall_at_k(recs, gt, k))
        aps.append(average_precision_at_k(recs, gt, k))

    return {
        "model":           None,
        f"precision@{k}":  round(float(np.mean(precisions)), 4),
        f"recall@{k}":     round(float(np.mean(recalls)),    4),
        f"map@{k}":        round(float(np.mean(aps)),        4),
        "n_queries":       len(valid_pids),
    }
