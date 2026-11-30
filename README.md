# Watch Value Tracker

Le prix demandé médian d'une montre de luxe sur le marché américain, selon sa référence, son état, et sa boîte et ses papiers.

## Les données (lab 0)

- 3 références, 70 annonces chacune (210 lignes), annonces américaines seulement, avec le lien de chaque annonce.
- État : GOOD, VERY GOOD, NEW. Boîte et papiers : naked, box or papers only, box and papers. Soit 9 cases par référence.
- Source : export CSV du Google Sheet tenu à la main. Base : MongoDB Atlas.

## Charger les données : maj.py

- Lit l'export CSV ; les cases vides deviennent None ; le prix et l'année sont convertis en nombres ; les colonnes sont harmonisées.
- Pour chaque annonce : insertion si son id est absent, mise à jour du statut s'il a changé, sinon rien. Un bilan s'affiche à la fin.
- Relançable sans doublons. Preuve en trois lancements : 
<ton Inserted 0 Maj 0 No change 217>
<ton Inserted 217 Maj 0 No change 0>
<ton Inserted 0 Maj 1 No change 216>

## Règle de l'id

- On ajoute toujours les nouvelles annonces en dessous.
- On ne supprime jamais une ligne.
- Une annonce finie passe au statut inactive.
- Pourquoi : filtrer via les annonces et id associé simplifie la gestion MongoDB.

## Installation

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Les identifiants Atlas vivent dans un fichier .env, jamais versionné (voir .gitignore).