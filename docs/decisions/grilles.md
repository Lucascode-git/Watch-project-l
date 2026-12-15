## Grille d'auto-revue, 1er décembre 2026 : watch-api.service et fiche de décision
1. Qu'est-ce qui casse en premier, et comment je m'en rendrais compte ?
Le plus probable : Atlas refuse la connexion parce que mon adresse IP a changé, si je travaille depuis un autre endroit ou si l'IP de ma box change. Atlas a deux serrures, la liste d'accès par IP et les identifiants du .env, et c'est la première qui bloque. Le processus Flask continue de tourner, donc systemctl status affiche « active (running) » : il ne montre rien. C'est journalctl --unit=watch-api -f qui montre les erreurs. Aujourd'hui, rien ne me prévient : je ne m'en rends compte qu'en ouvrant mon URL.

2. Qui peut accéder à quoi, et pourquoi ce droit-là plutôt qu'un plus petit ?
L'API tourne sous ubuntu, qui a sudo sans mot de passe : une faille dans l'API donne toute la VM. J'accepte ce risque ce soir, parce que la VM n'est joignable que depuis mon Mac. Jeudi, sur le serveur public, l'API reste ouverte, c'est son rôle, mais je ferme l'accès SSH avec une clé et je fais tourner l'API sous un compte dédié sans sudo.

3. Combien ça coûte par mois, et quelle ligne coûte le plus ?
Serveur Scaleway : environ 6,70 € TTC par mois, à confirmer jeudi, avec le coût de l'IPv4 et des options. Atlas : 0 €. La ligne la plus chère est l'abonnement mensuel du serveur.

4. Quelle option j'ai écartée, et quel est le meilleur argument en sa faveur ?
EnvironmentFile au lieu du .env. Son meilleur argument : les identifiants sont dans un fichier sous /etc que seul root peut lire. systemd l'ouvre avant de lancer l'API et lui passe les valeurs, mais le compte de l'API ne peut pas ouvrir le fichier lui-même. Cette protection ne vaut que si ce compte n'a pas sudo : je fais donc les deux ensemble jeudi.

5. Si je n'avais que la moitié du temps, qu'est-ce que je couperais ?
Indispensable : la fiche du service, daemon-reload, enable avec WantedBy, Restart=always, et le redémarrage pour la preuve. Ce qui pouvait attendre : le survol (System V, initramfs) et une partie du rappel allongé. La comparaison des hébergeurs n'est pas à couper : elle a éliminé OVH, trop loin d'Atlas, et m'a donné Hetzner en secours.


## Grille d'auto-revue, 6 décembre 2026 : functions.py 
1. Ce qui casse : une donnée absente ou mal écrite, que ce soit une référence, un état ou le status. Comment je le vois : aujourd'hui, ton total de 217 ; en semaine 4, une erreur renvoyée par la route.

2. Aujourd'hui, mes données de prix sont lues avec un seul compte Atlas, en lecture et écriture. Ses identifiants sont dans le .env, en 600 : seul lucas peut le lire, et donc aussi tout ce qui peut utiliser sudo. En semaine 4, je crée deux comptes Atlas : l'écriture pour le script de chargement, la lecture seule pour l'API, pour que mes annonces ne risquent rien si l'API est attaquée. Sur le serveur, le service tournera sous un compte sans sudo, pour que personne d'autre ne puisse lire ces identifiants. 

3. Le coût : le serveur loué, environ 6 € par mois, c'est la ligne la plus lourde, et le nom de domaine, 10,90 € par an. Dans le code, ce qui coûte le plus, c'est load_listings, qui lit toutes les annonces sur Atlas. L'API calcule donc les 27 fiches une seule fois, à son démarrage, et les garde en mémoire. Après la mise à jour mensuelle, je lance le script de chargement, puis sudo systemctl restart watch-api. Option écartée : ranger les fiches dans Atlas, ce qui coûterait un aller-retour réseau à chaque requête.

4. Option écartée : calculer les filtres sur la médiane de la référence. Son meilleur argument : sur 70 annonces, cette médiane est stable, alors que celle d'une case à deux ou trois annonces ne veut presque rien dire. Je l'ai écartée parce que les prix d'une même référence peuvent s'écarter de plus de 30 % d'un état à l'autre : le test sur le Sheet écartait à tort 4 Submariner neuves.

5. Avec la moitié du temps, je ne couperais que le filtre à 30 % : la médiane résiste déjà aux prix extrêmes. Le reste est le cœur de l'application : sans les cases et les voisines, je n'aurais plus le prix qui correspond à l'état et à la boîte de la montre. 


## Grille d'auto-revue, 7 décembre 2026 : functions.py 
1. Ce qui casse en premier. Atlas injoignable au démarrage, à cause de l'URI ou de l'accès réseau. Tu vois ServerSelectionTimeoutError après 3 s dans journalctl, le service ne démarre pas, et systemd réagit selon son Restart. Le plus discret : un chargement qui saute des annonces. Tu le vois dans la ligne INFO du nombre d'annonces chargées et dans les WARNING.

2. Qui accède à quoi. Seul le chargement au démarrage parle à Atlas, avec l'URI du .env. La route lit seulement cases en mémoire. Le journal contient les causes et les saisies refusées, jamais l'URI. La trace ne sort jamais dans la réponse HTTP.

3. Ce que ça coûte. Une lecture d'environ 210 annonces au lancement, aucune par requête, aucun client en attente d'Atlas. Le prix à payer : un redémarrage après la mise à jour mensuelle.

4. Option écartée. La lecture à chaque requête. Son meilleur argument : des données toujours fraîches, sans redémarrage ni oubli après la mise à jour. Tu l'as écartée parce que les données bougent une fois par mois et que chaque requête dépendrait d'Atlas. À revoir si les annonces changeaient plusieurs fois par jour.

5. Avec la moitié du temps. Je garde l'harmonisation commune, les codes 400 et 503 et le chargement au démarrage. Je coupe les tests fins de conversion de prix et les logging.debug détaillés. Ce point est ma proposition, pas ta décision : corrige-le avant de recopier la grille dans ton dépôt.


## 8 décembre 2026 : journaux serveur et API
estimate.log : aucun mécanisme ne le fait tourner (ni journald, ni logrotate). Sur le serveur, il grossira jusqu'à remplir le disque. À décider jeudi matin, quand l'API arrive sur le serveur : écrire au journal, une règle logrotate, ou la rotation par Python.

# Grille d'auto-revue, 10 décembre 2026 : l'API sur l'Instance
1. Ce qui casse en premier
- Atlas refuse l'adresse du serveur : l'API ne démarre pas (journal : « SSL handshake failed »).
- Une erreur de code poussée arrive telle quelle au git pull : le CI de vendredi l'arrêtera.
- Les annonces sont chargées au démarrage : après la mise à jour mensuelle, il faut redémarrer.
- Je m'en rends compte au curl suivant, sans alerte. Cause : sudo journalctl -u watch-api -n 50

2. Qui accède à quoi
- Fichier du secret : root seul (600) ; systemd le lit et donne l'URI au processus.
- L'API tourne sous watch-api : sans mot de passe, sans shell, sans sudo, sans écriture dans /opt.
- Un attaquant dans l'API lit l'URI en mémoire et utilise Atlas avec ses droits ;
  il ne modifie pas le disque, ne devient pas root, n'entre pas en SSH.
- Plus petit droit possible : un utilisateur Atlas en lecture sur WATCH seule (à vérifier).

3. Le coût
- Instance + IPv4 : environ 10 € par mois en continu (prix exact : fiche 0001, à compléter).
- Arrêtée hors exercices ; ce qui reste facturé à l'arrêt : à vérifier chez Scaleway.
- Atlas : gratuit.

4. L'option écartée
- Un fichier de journal : historique long et messages de l'API seule.
- Choisi : le journal, borné par journald, sans droit d'écriture pour le service.
  Compensation : journalctl -u watch-api -p 4

5. Avec la moitié du temps
- Coupé : l'utilisateur Atlas en lecture seule, tant que l'API n'est pas ouverte sur Internet.
- Jamais coupé : [à compléter, avec la raison]

# Grille d'auto-revue, 10 décembre 2026 : pytest
- Ce qui casse en premier. Les noms de clés. Tes tests écrivent price_dollars à la main. Si la colonne change de nom dans Atlas, compute_listing saute toutes les annonces en production, alors que les tests restent verts. Signe à surveiller : une rafale de « Skipped, no price » dans le journal, et un nombre d'annonces chargées qui s'effondre.
- Qui accède à quoi. Les tests ne touchent ni Atlas, ni le .env, ni le réseau. functions.py s'importe sans connexion, puisque Atlas n'est lu que dans app.py. Le CI n'a donc besoin d'aucun secret.
- Ce que ça coûte. Moins d'une seconde par lancement. L'entretien porte sur les attendus calculés à la main : ils ne changent pas avec les données du mois, seulement si tes règles du 5 décembre changent.
- L'option écartée. Tester par la route Flask (client de test) ou contre une base de test. Son meilleur argument : elle teste le vrai chemin, avec la route, les codes HTTP et le journal.
- Avec la moitié du temps. Je garderais la case valide, un seul refus (la référence), None, les prix illisibles et l'harmonisation. Je couperais les refus de condition et de box_papers : c'est le même mécanisme que la référence.
* pas ATLAS : 
- Le réseau peut manquer : le test échoue alors que ton code est juste.
- La liste d'accès en /32 : la machine qui lance les tests, celle du CI par exemple, n'y est pas, donc Atlas la refuse.
- Les données changent chaque mois : tes attendus deviendraient faux à chaque mise à jour. Et un test qui contacte la base aurait besoin de l'URI, donc 
d'un secret de plus à protéger.


## Grille d'auto-revue : chargement CSV vers Atlas (14 déc.)

1. Ce qui casse en premier, et comment je m'en rends compte
- Watchprices.csv absent ou mal nommé : FileNotFoundError au lancement, rien n'est chargé.
- Atlas injoignable (réseau, liste d'accès, URI) : ServerSelectionTimeoutError au premier appel (lecture des annonces retirées), après environ 30 s ; rien n'est chargé.
- Colonne attendue absente : ValueError « missing columns », avant la première ligne ; rien n'est chargé.
- Coupure en cours de chargement : arrêt au milieu ; Atlas contient les lignes déjà passées ; relancer est sans risque grâce à l'upsert.
- Colonne non contrôlée renommée (slug, modele) : aucune erreur, un champ en plus dans Atlas, visible seulement en ouvrant un document ; à ajouter à EXPECTED_COLUMNS.
- Ligne invalide ou id en double : écartée, WARNING dans le journal, listée dans load_summary.json.

2. Qui peut accéder à quoi, et pourquoi ce droit-là
- Script de chargement : utilisateur Atlas en lecture-écriture, depuis mon Mac ; URI dans .env, ignoré par Git.
- API : utilisateur Atlas en lecture seule ; si l'API est compromise, elle ne peut ni modifier ni supprimer une annonce.
- load_summary.json : dans .gitignore.
- Watchprices.csv : [dans .gitignore / dans le dépôt], à trancher avant la v0.1 publique.

3. Combien ça coûte, et quelle ligne coûte le plus
- 0 € aujourd'hui : le script tourne sur mon Mac et Atlas ne facture rien.
- Coût réel : un appel à Atlas par annonce, soit environ 210 allers-retours par chargement. Avec l'historique sur 5 ans (lab 2), passer à bulk_write.

4. Option écartée
- Contrôle des id en double dans read_csv.py plutôt que dans maj.py (testable par pytest sans Atlas).
- Écartée : le garder dans maj.py.

5. Ce que je couperais avec la moitié du temps
- Le résumé JSON : le bilan est déjà affiché par logging.info.
- Contre-argument : le journal disparaît avec le terminal ; au lab 2, le collecteur tournera seul la nuit, et seul un fichier gardera la trace du chargement.