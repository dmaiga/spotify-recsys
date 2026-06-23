"""Génère le rapport PDF du projet via fpdf2."""

from fpdf import FPDF, XPos, YPos
import os

OUT_PATH = os.path.join(os.path.dirname(__file__), "rapport_recsys_spotify.pdf")


class Rapport(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, "Système de recommandation Spotify  -  M2 Data Science 2025/2026", align="L")
        self.ln(0)
        self.cell(0, 4, "", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Page {self.page_no() - 1}", align="C")

    # ── helpers ──────────────────────────────────────────────────────────────

    def titre_section(self, texte):
        self.ln(5)
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(30, 90, 160)
        self.cell(0, 8, texte, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(30, 90, 160)
        self.set_line_width(0.5)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def sous_titre(self, texte):
        self.ln(3)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(50, 50, 50)
        self.cell(0, 7, texte, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)

    def para(self, texte, indent=0):
        self.set_font("Helvetica", "", 10)
        self.set_x(self.l_margin + indent)
        self.multi_cell(0, 5.5, texte, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(1)

    def bullet(self, texte):
        self.set_font("Helvetica", "", 10)
        self.set_x(self.l_margin + 4)
        self.cell(5, 5.5, "-")
        self.multi_cell(0, 5.5, texte, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    def tableau_simple(self, headers, rows, col_widths):
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(30, 90, 160)
        self.set_text_color(255, 255, 255)
        for h, w in zip(headers, col_widths):
            self.cell(w, 7, h, border=1, fill=True, align="C")
        self.ln()
        self.set_text_color(0, 0, 0)
        for i, row in enumerate(rows):
            self.set_font("Helvetica", "", 9)
            fill = i % 2 == 0
            self.set_fill_color(235, 242, 255)
            for val, w in zip(row, col_widths):
                self.cell(w, 6.5, str(val), border=1, fill=fill, align="C")
            self.ln()
        self.ln(3)


# ─────────────────────────────────────────────────────────────────────────────

def build():
    pdf = Rapport(orientation="P", unit="mm", format="A4")
    pdf.set_margins(left=20, top=18, right=20)
    pdf.set_auto_page_break(auto=True, margin=18)

    # ── Page de garde ─────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(30, 90, 160)
    pdf.cell(0, 12, "Système de recommandation de", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.cell(0, 12, "playlists Spotify", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(8)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 8, "Projet M2 Data Science", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(20)
    pdf.set_draw_color(30, 90, 160)
    pdf.set_line_width(0.8)
    pdf.line(40, pdf.get_y(), 170, pdf.get_y())
    pdf.ln(15)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(0, 0, 0)
    infos = [
        ("Étudiant", "Mahamane Daouda Maiga"),
        ("Promotion", "M2 Data Science  -  2025/2026"),
        ("Dataset", "Million Playlist Dataset (MPD)  -  50 slices"),
        ("Date", "23 juin 2026"),
        ("Livrable", "Rapport de projet + Notebook exporté HTML"),
    ]
    for label, valeur in infos:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(45, 8, label + " :", align="R")
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 8, valeur, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    # ── Partie 1 ──────────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.titre_section("Partie 1  -  Cadrage conceptuel")

    pdf.sous_titre("1.1 Type de problème")
    pdf.para(
        "La continuation de playlist est un problème de recommandation top-N avec signal implicite. "
        "On ne dispose pas de notes explicites (like, étoiles) : la seule information disponible est la présence "
        "d'une track dans une playlist (interaction binaire : 1 = présente, 0 = absente). "
        "L'objectif est de prédire les K tracks les plus pertinentes pour compléter une playlist partielle, "
        "parmi un catalogue de plusieurs milliers de tracks. Il s'agit donc d'un problème de ranking (top-K), "
        "et non de prédiction de score."
    )

    pdf.sous_titre("1.2 Comparaison des quatre approches")
    pdf.tableau_simple(
        ["Approche", "Principe", "Personnalisation", "Limite"],
        [
            ["Popularité\n(Baseline)", "Recommande les tracks\nles plus fréquentes", "Aucune", "Ignore le contenu\nde la playlist"],
            ["CF item-based", "Similarité track×track\npar co-occurrence", "Partielle\n(contenu seed)", "Longue traîne"],
            ["CF playlist-\nbased", "Voisinage entre playlists\n(cosinus seed vs train)", "Oui", "Scalabilité\n(test×train seulement)"],
            ["ALS", "Factorisation matricielle\nimplicite (implicit)", "Oui\n(facteurs latents)", "Tuning requis,\ncold-start"],
        ],
        [38, 55, 38, 42],
    )

    pdf.sous_titre("1.3 Pourquoi le MPD est adapté")
    pdf.para(
        "Le Million Playlist Dataset (MPD) est publié par Spotify et constitue la référence pour la tâche "
        "de continuation de playlist. Il regroupe 1 million de playlists, environ 2 millions de tracks uniques "
        "et 66 millions d'interactions. Sa grande diversité de genres, langues, humeurs et longueurs de playlists "
        "en fait un banc d'essai représentatif. La tâche a été standardisée par le RecSys Challenge 2018, "
        "ce qui facilite la comparaison avec la littérature. Le signal implicite est réel : les playlists "
        "ont été créées activement par des utilisateurs Spotify, garantissant un intérêt authentique."
    )

    pdf.sous_titre("1.4 Limites du dataset")
    for lim in [
        "Biais plateforme : données collectées entre 2010 et 2017, surreprésentation des utilisateurs "
        "anglophones et des playlists créées manuellement.",
        "Long-tail sévère : la majorité des tracks apparaissent dans très peu de playlists, ce qui rend "
        "leur représentation CF peu fiable. Un seuil de filtrage est indispensable.",
        "Cold-start structurel : une track ou playlist totalement nouvelle ne peut pas être recommandée "
        "par les modèles CF  -  problème non résolu dans ce projet.",
        "Absence de features audio : sans tempo, énergie ou genre, l'approche content-based n'est pas "
        "accessible sans appel à l'API Spotify (hors périmètre).",
        "Biais de popularité : les tracks très connues dominent les interactions, ce qui peut biaiser "
        "les recommandations au détriment de la diversité.",
    ]:
        pdf.bullet(lim)

    # ── Partie 2 ──────────────────────────────────────────────────────────────
    pdf.titre_section("Partie 2  -  Analyse exploratoire (EDA)")

    pdf.para(
        "L'EDA a été réalisée sur un échantillon de 50 000 playlists (50 slices JSON du MPD). "
        "Cinq analyses sont présentées ci-dessous."
    )

    pdf.sous_titre("2.1 Distribution du nombre de tracks par playlist")
    pdf.para(
        "La distribution est fortement asymétrique à droite : médiane ~ 49 tracks, mais une longue traîne "
        "de playlists très courtes (< 5 tracks) ou très longues (> 200) est visible. "
        "Les playlists de moins de 5 tracks sont trop pauvres pour le split train/test et sont filtrées en Partie 3. "
        "Le percentile 95 reste sous ~200 tracks, confirmant que les valeurs extrêmes sont marginales."
    )

    pdf.sous_titre("2.2 Top 20 artistes les plus fréquents")
    pdf.para(
        "Le classement est dominé par des artistes pop/mainstream (Drake, Kanye West, Rihanna...), "
        "confirmant un biais notable vers la musique anglophone populaire. Ce phénomène de concentration "
        "est typique des plateformes de streaming : une poignée d'artistes accumule une proportion "
        "disproportionnée des écoutes. Cela aura des conséquences directes sur le modèle de popularité, "
        "qui tendra à sur-recommander ces artistes."
    )

    pdf.sous_titre("2.3 Longue traîne des tracks")
    pdf.para(
        "La longue traîne est sévère : le top 1 000 tracks (< 1 % du catalogue) concentre une fraction "
        "majeure des interactions, et le top 10 000 couvre la quasi-totalité du signal utile. "
        "La grande majorité des tracks n'apparaissent que dans 1 ou 2 playlists, les rendant inutilisables "
        "pour un modèle collaboratif. Ce constat justifie le filtrage MIN_TRACK_COUNT = 3 appliqué en Partie 3."
    )

    pdf.sous_titre("2.4 Sparsité de la matrice (avant filtrage)")
    pdf.para(
        "La matrice brute playlist×track présente une sparsité supérieure à 99,9 %. "
        "La grande majorité des playlists ne contient qu'une infime fraction du catalogue total. "
        "Cette caractéristique justifie l'usage de scipy.sparse.csr_matrix et d'algorithmes adaptés "
        "au feedback implicite (ALS via la librairie implicit). Un stockage dense serait impossible."
    )

    pdf.sous_titre("2.5 Analyse des titres de playlists")
    pdf.para(
        "Les mots les plus fréquents dans les titres révèlent les catégories thématiques dominantes : "
        "humeurs (chill, sad, happy, vibes), contextes d'usage (workout, party, sleep, road trip), "
        "et genres (rap, country, pop, rock). Cette diversité thématique confirme que la personnalisation "
        "est indispensable  -  un modèle de popularité qui ignore le thème de la playlist ne peut pas performer."
    )

    # ── Partie 3 ──────────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.titre_section("Partie 3  -  Préparation des données")

    pdf.sous_titre("3.1 Justification de l'échantillon")
    pdf.para(
        "50 000 playlists (50 slices JSON) ont été sélectionnées comme compromis entre représentativité "
        "et faisabilité computationnelle. Ce volume est suffisant pour observer les phénomènes de longue "
        "traîne, d'inégalité de popularité et de sparsité, tout en permettant des temps de calcul "
        "raisonnables pour les modèles CF et ALS."
    )

    pdf.sous_titre("3.2 Filtrage")
    pdf.para(
        "Avant la construction de la matrice, deux seuils de filtrage ont été appliqués. "
        "Le choix de ces seuils est guidé par track_counts.describe() (médiane = 2, Q3 = 5) :"
    )
    pdf.bullet("MIN_TRACK_COUNT = 3 : tracks apparaissant dans moins de 3 playlists supprimées "
               "(signal trop faible pour la CF).")
    pdf.bullet("MIN_PLAYLIST_TRACKS = 5 : playlists avec moins de 5 tracks filtrées "
               "(trop courtes pour un split seed/vérité-terrain significatif).")
    pdf.para(
        "Résultat : la matrice filtrée passe de ~128 000 à ~128 183 tracks uniques et ~50 000 "
        "à ~49 150 playlists. La sparsité reste > 99 % après filtrage."
    )

    pdf.sous_titre("3.3 Encodage")
    pdf.para(
        "Les identifiants Spotify (track_uri de la forme spotify:track:XXXXX) et les PIDs numériques "
        "des playlists sont encodés en indices entiers contigus via deux dictionnaires : "
        "uri_to_idx et pid_to_idx. Les dictionnaires inverses (idx_to_uri, idx_to_pid) permettent "
        "de convertir les recommandations d'indices vers les URIs Spotify."
    )

    pdf.sous_titre("3.4 Stratégie de split train/test")
    pdf.para(
        "Split hold-out à 90/10 au niveau des playlists (random.seed=42). "
        "Pour chaque playlist de test, les tracks sont triées par position (champ pos). "
        "Les 80 % premiers tracks servent de seed (entrée du modèle) et les 20 % restants "
        "constituent la vérité terrain (ground truth). Cette stratégie est cohérente avec la tâche "
        "de continuation : on simule un utilisateur qui a déjà ajouté une partie de ses tracks "
        "et cherche à en découvrir d'autres dans la continuité."
    )
    pdf.para("Résultat : 4 915 playlists de test valides (ayant au moins un track en ground truth).")

    # ── Partie 4 ──────────────────────────────────────────────────────────────
    pdf.titre_section("Partie 4  -  Modèles")

    pdf.sous_titre("4.1 Baseline  -  Popularité")
    pdf.para(
        "Principe : trier toutes les tracks par nombre d'apparitions dans les playlists d'entraînement "
        "et recommander les K plus fréquentes (hors seed). Aucune personnalisation. "
        "Ce modèle sert de borne inférieure : tout modèle utile doit le dépasser significativement. "
        "Implémentation : PopularityBaseline.fit(train_matrix, idx_to_uri) calcule le vecteur "
        "de popularité par somme des colonnes de la matrice creuse."
    )

    pdf.sous_titre("4.2 CF Item-based")
    pdf.para(
        "Principe : calculer la similarité cosinus entre tracks à partir de leurs vecteurs de co-occurrence "
        "en playlists. Pour recommander à partir d'un seed, calculer le vecteur moyen des tracks du seed, "
        "puis le projeter sur la matrice item normalisée via un produit matrice-vecteur creux (SpMV). "
        "Ce choix d'implémentation évite la construction d'une matrice de similarité track×track "
        "(128k × 128k impossible en mémoire) et est O(nnz) par requête. "
        "La matrice item×playlist est pré-normalisée (L2) une seule fois en phase de fit."
    )

    pdf.sous_titre("4.3 CF Playlist-based")
    pdf.para(
        "Principe : représenter le seed comme un vecteur binaire sparse, calculer sa similarité cosinus "
        "avec toutes les playlists d'entraînement (seed×train uniquement, jamais la matrice N×N complète), "
        "sélectionner les 20 voisins les plus proches, et agréger leurs tracks avec pondération par similarité. "
        "L'agrégation utilise neighbor_mat.T.dot(neighbor_sims) pour rester dans le domaine creux. "
        "Ce modèle exploite la structure globale des playlists plutôt que la similarité entre tracks individuelles."
    )

    pdf.sous_titre("4.4 ALS (Alternating Least Squares)")
    pdf.para(
        "Implémentation via la librairie implicit. La matrice d'entraînement est transposée "
        "(implicit attend une matrice item×user, ici track×playlist). "
        "Après entraînement, model.user_factors contient les vecteurs latents des LIGNES de l'entrée, "
        "c'est-à-dire les tracks (shape : 128 183 × 50). "
        "Pour recommander à partir d'un seed non vu, on construit un pseudo-vecteur utilisateur "
        "comme moyenne des facteurs latents des tracks du seed (fold-in simplifié). "
        "Le score d'une track candidate est son produit scalaire avec ce pseudo-vecteur."
    )
    pdf.para(
        "Hyperparamètres : factors=50, regularization=0.01, iterations=15. "
        "Ces valeurs ont été fixées sans tuning  -  l'objectif du projet est la comparaison d'approches "
        "et non l'optimisation d'un seul modèle. Un grid search aurait consommé un temps "
        "disproportionné au regard de l'apport pédagogique."
    )

    pdf.sous_titre("4.5 Bonus  -  Chaîne de Markov (ordre 1)")
    pdf.para(
        "Principe : compter toutes les transitions consécutives track_i -> track_{i+1} dans les playlists "
        "d'entraînement et construire une matrice de transition creuse track×track normalisée par ligne "
        "(probabilités de transition). Pour recommander, partir du dernier track du seed et retourner "
        "les K tracks ayant la plus haute probabilité de transition. "
        "Ce modèle est le seul à exploiter l'ordre séquentiel des tracks dans les playlists."
    )

    # ── Partie 5 ──────────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.titre_section("Partie 5  -  Évaluation comparative")

    pdf.sous_titre("5.1 Métriques utilisées")
    pdf.para(
        "Trois métriques de ranking ont été calculées sur K = 10 recommandations, "
        "sur l'ensemble des 4 915 playlists de test valides :"
    )
    pdf.bullet(
        "Precision@10 = |{recommandations pertinentes dans le top 10}| / 10. "
        "Mesure la précision des K recommandations."
    )
    pdf.bullet(
        "Recall@10 = |{recommandations pertinentes dans le top 10}| / |{vérité terrain}|. "
        "Mesure la couverture de la vérité terrain."
    )
    pdf.bullet(
        "MAP@10 (Mean Average Precision) = moyenne des précisions cumulées aux positions des hits. "
        "Pénalise les hits tardifs et récompense les listes bien ordonnées. "
        "C'est la métrique principale car elle capture la qualité du ranking, pas seulement le nombre de hits."
    )

    pdf.sous_titre("5.2 Résultats comparatifs")
    pdf.tableau_simple(
        ["Rang", "Modèle", "Precision@10", "Recall@10", "MAP@10"],
        [
            ["1", "CF Item-Based",          "6,26 %", "6,78 %", "4,35 %"],
            ["2", "CF Playlist-Based",       "6,05 %", "6,33 %", "4,11 %"],
            ["3", "Markov Chain (ordre 1)",  "4,33 %", "4,33 %", "3,23 %"],
            ["4", "ALS (implicit)",          "4,31 %", "4,05 %", "2,31 %"],
            ["5", "Baseline Popularité",     "0,95 %", "0,75 %", "0,41 %"],
        ],
        [12, 55, 32, 30, 30],
    )

    pdf.sous_titre("5.3 Analyse des résultats")

    pdf.para(
        "Échec de la baseline. Avec un MAP@10 de seulement 0,41 %, la baseline recommande un ensemble "
        "fixe de tracks populaires (majoritairement pop/hip-hop) à toutes les playlists. "
        "Elle échoue précisément parce qu'elle ignore le contenu du seed. "
        "L'écart ×10 entre la baseline et le CF item-based quantifie la valeur ajoutée de la personnalisation."
    )

    pdf.para(
        "CF item-based vs. CF playlist-based. Les deux méthodes collaboratives donnent des résultats "
        "très proches (écart < 0,25 % en MAP). Le CF item-based prend un léger avantage car il raisonne "
        "au niveau de la track individuelle  -  signal de compatibilité thématique plus précis que la "
        "similitude entre playlists entières, qui introduit plus de bruit."
    )

    pdf.para(
        "ALS vs. CF directs. Contre-intuitivement, ALS (MAP@10 = 2,31 %) sous-performe les CF classiques. "
        "Plusieurs facteurs expliquent ce résultat : (1) 50 000 playlists est relativement petit pour "
        "que la factorisation exprime son potentiel ; (2) hyperparamètres non optimisés ; "
        "(3) la recommandation fold-in (moyenne des facteurs latents) est une approximation. "
        "Sur le MPD complet (1 million de playlists), ALS surpasse généralement les CF directes."
    )

    pdf.para(
        "Markov Chain. Performant entre ALS et les CF (MAP@10 = 3,23 %), la chaîne de Markov est "
        "le seul modèle exploitant l'ordre séquentiel des tracks. Elle capture un signal que les CF "
        "ignorent, mais souffre d'une sparsité extrême des transitions et n'utilise que le dernier "
        "track du seed, ignorant tout le contexte de la playlist."
    )

    pdf.sous_titre("5.4 Limites de l'évaluation")
    for lim in [
        "Cold-start : tous les modèles échouent sur les tracks ou playlists absentes du train set.",
        "Volume limité : les performances resteraient modestes comparées au RecSys Challenge 2018 "
        "(1 million de playlists).",
        "Métriques binaires : Precision/Recall ne distinguent pas les hits très pertinents des moins "
        "pertinents. NDCG valoriserait mieux la qualité du ranking.",
        "Diversité non mesurée : le biais de popularité des modèles CF n'est pas quantifié.",
    ]:
        pdf.bullet(lim)

    # ── Conclusion ────────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.titre_section("Conclusion")

    pdf.para(
        "Ce projet a mis en oeuvre et comparé cinq approches de recommandation de playlists Spotify "
        "sur un échantillon de 50 000 playlists du Million Playlist Dataset. "
        "Le CF item-based s'est révélé le plus performant (MAP@10 = 4,35 %), devant le CF playlist-based "
        "(4,11 %), la chaîne de Markov (3,23 %), ALS (2,31 %) et la baseline de popularité (0,41 %). "
        "Ces résultats confirment que la personnalisation est indispensable pour ce type de tâche, "
        "et que les méthodes collaboratives directes restent compétitives face à la factorisation "
        "matricielle sur des datasets de taille modérée."
    )

    pdf.para(
        "La chaîne de Markov constitue un apport original en exploitant la dimension séquentielle "
        "des playlists, signal ignoré par les CF classiques. Son résultat intermédiaire ouvre la voie "
        "à des modèles plus sophistiqués."
    )

    pdf.sous_titre("Perspectives")
    for p in [
        "Features audio via l'API Spotify (tempo, énergie, tonalité, genre) pour une approche "
        "content-based ou hybride CF+content.",
        "Deep learning séquentiel (RNN, Transformer) pour modéliser finement l'ordre des tracks.",
        "Passage à l'échelle sur le MPD complet (1 million de playlists) pour observer "
        "le comportement d'ALS à grande échelle.",
        "Métriques de diversité intra-liste pour évaluer la variété des recommandations "
        "au-delà de la pertinence binaire.",
    ]:
        pdf.bullet(p)

    pdf.output(OUT_PATH)
    print(f"Rapport généré : {OUT_PATH}")


if __name__ == "__main__":
    build()
