"""Chargement des slices JSON du dataset MPD (Million Playlist Dataset)."""

import json
import os
import glob
import pandas as pd

DATA_DIR = os.path.join(
    os.path.dirname(__file__), "..", "data", "raw", "archive", "data"
)


def load_slices(n: int = 50, data_dir: str = DATA_DIR) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Charge les N premiers slices JSON et retourne (df_playlists, df_tracks).

    df_playlists : une ligne par playlist (pid, name, num_tracks, num_followers)
    df_tracks    : une ligne par (playlist, track) avec pid, track_uri, track_name,
                   artist_name, album_name, pos
    """
    fichiers = sorted(glob.glob(os.path.join(data_dir, "*.json")))[:n]
    if not fichiers:
        raise FileNotFoundError(f"Aucun fichier JSON trouvé dans : {data_dir}")

    lignes_playlists = []
    lignes_tracks = []

    for chemin in fichiers:
        with open(chemin, encoding="utf-8") as f:
            donnees = json.load(f)

        for pl in donnees["playlists"]:
            lignes_playlists.append({
                "pid":           pl["pid"],
                "name":          pl.get("name", ""),
                "num_tracks":    pl["num_tracks"],
                "num_followers": pl.get("num_followers", 0),
            })

            for track in pl["tracks"]:
                lignes_tracks.append({
                    "pid":         pl["pid"],
                    "track_uri":   track["track_uri"],
                    "track_name":  track["track_name"],
                    "artist_name": track["artist_name"],
                    "album_name":  track["album_name"],
                    "pos":         track["pos"],
                })

    df_playlists = pd.DataFrame(lignes_playlists)
    df_tracks = pd.DataFrame(lignes_tracks)

    return df_playlists, df_tracks
