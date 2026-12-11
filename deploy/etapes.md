## 1
Créer le compte de system 
Command: sudo adduser --system --group --no-create-home watch-api
Check: getent passwd or grep watch-api /etc/passwd watch-api 
	-> ends with /nonexistent:/usr/sbin/nologin
Result: watch-api:x:110:111::/nonexistent:/usr/sbin/nologin  OK

## 2
Creation fichier acceuil API et don droits a lucas: 
Command: sudo mkdir /opt/watch-api -> sudo chown lucas:lucas /opt/watch-api
Check: ls -ld /opt/watch-api
Result: d lucas:lucas

## 3 
Ajoute git clone dans API : venv, import venv, pip install -r requirements.txt
Command: git clone URL /opt/watch-api -> sudo apt install python3-venv
	-> python3 -m venv /opt/watch-api/.venv 
	-> /opt/watch-api/.venv/bin/pip install -r /opt/watch-api/requirements.txt
Check: sudo -u watch-api /opt/watch-api/.venv/bin/python -c"print('ok')"
	-> sudo -u watch-api touch /opt/watch-api/test
Result: ok
	-> refusé
 
## 4
Créer dossier watch-api dans /etc puis ajouter clé dans .env
Command: sudo mkdir /etc/watch-api 
	-> sudo nano /etc/watch-api/watch-api.env 
	-> sudo chmod 600 /etc/watch-api/watch-api.env
Check: ls -l /etc/watch-api
	-> sudo -u watch-api cat /etc/watch-api/watch-api.env
Result: rw root:root
	-> refusé

## IP ATLAS
Ajout IP du serveur dans IP acceptés par Atlas
Command: curl -4 ifconfig.me
Result : IPV4 -> à ajouter avec /32

## 5
Créer le fichier watch-api.service
Command: sudo nano /etc/systemd/system/watch-api.service
Check: systemd-analyze verify
	-> systemctl cat watch-api
Result: 
2 error qui doivent etre géré par sytem sinon ok (test sans lancé)
	->[Unit]
Description=Watch-API running on Flask
Wants=network-online.target
After= network-online.target

[Service]
Type=simple
Restart=always ## always: relaunch on any exit, including TERM (only "systemctl stop" keeps it down)
RestartSec=5s ## 5s between relaunches: start limit (5 starts in 10s) is never reached
User=watch-api
Group=watch-api
WorkingDirectory=/opt/watch-api
EnvironmentFile=/etc/watch-api/watch-api.env
ExecStart=/opt/watch-api/.venv/bin/flask --app app run --port 5001

[Install]
WantedBy=multi-user.target

## JOURNAUX
filenam retiré de basicConfig -> uniques journaux : journald et rsyslog
Raison: gestion disk autonome / recuperation log de app.py par journald

## 6 
Update les modifs et mettre en ligne 
Command: sudo systemctl daemon-reload -> sudo systemctl enable --now watch-api
Check: sudo journalctl -u watch-api -f
Result: API live 

## 7 
Test avec curl flask port 5001
Check: curl -si 'http://127.0.0.1:5001/v1.0/api/estimate?reference=116610LN&condition=new&box_papers=box%20papers'
	-> ps -o user,pid,cmd PID
Result: HTTP/1.1 200 OK {"reference":"116610LN","condition":"new","box_papers":"box papers","listings_count":11,"median_price":18413,"method":"case","warning":null}
	-> USER         PID CMD
	   watch-a+   28969 /opt/watch-api/.venv/bin/python3 /opt/watch-api/.venv/bin/flask --app a

# Trajet 1 : de mon Mac à mon API
## Aujourd'hui (port de l'API fermé au groupe de sécurité)
### a) Mon Mac vers l'Instance, en SSH
1. Mac : ssh lucas@195.154.151.205.
   Application : SSH (espace utilisateur). Transport : TCP vers le port 22 (noyau du Mac).
   Internet : source = adresse locale du Mac ; destination = 195.154.151.205.
2. Box : le paquet part en Wi-Fi (couche physique) jusqu'à la box, le routeur de mon réseau local.
3. Internet : la box l'envoie sur Internet ; l'adresse source vue sur Internet devient l'adresse publique de la box (pourquoi : séance 10, « ? »).
   Les routeurs ne lisent que l'adresse de destination (couche internet).
4. Groupe de sécurité Scaleway : lit l'adresse source (internet) et le port (transport).
   Règle : Accept TCP 22 depuis l'adresse de ma box en /32 → le paquet passe.
5. Interface réseau de l'Instance : reçoit le paquet à son adresse IPv4 (lue avec ip address).
6. Noyau de l'Instance : remonte la pile ; internet (c'est bien mon adresse), transport (port 22) → remet les données à sshd.
7. sshd : vérifie ma clé (authorized_keys) → je suis connecté en lucas.

### b) Sur l'Instance, mon curl vers mon API
1. curl "localhost:5001/estimate?reference=…" : requête HTTP GET (application), TCP vers le port 5001 (transport), destination localhost = 127.0.0.1 (internet).
2. Interface lo (bouclage) : le paquet ne sort jamais de la machine ; ni Wi-Fi, ni Internet, ni groupe de sécurité.
3. Noyau de l'Instance : redescend puis remonte la pile dans la même machine → remet la requête au processus qui écoute sur 5001.
4. Mon API (sous watch-api, déjà lancée par systemd) : lit la requête HTTP, calcule la fiche avec les annonces chargées en mémoire au démarrage, répond par le même chemin.
   Aucun appel à Atlas pendant la requête.

## Semaine 5 (avec nginx et le port ouvert) : le trajet d'un utilisateur
Étapes 1 à 3 identiques (son poste, sa box, Internet).
4. Groupe de sécurité : laissera passer le port de nginx (séance 9 et semaine 5, « ? »).
5. à 7. Interface de l'Instance, noyau, puis nginx et mon API (détail en semaine 5).

# Trajet 2 : de mon API à Atlas (une seule fois, au démarrage)
1. systemd (root) lit /etc/watch-api/watch-api.env (600) et lance python sous watch-api, avec MONGODB_URI dans son environnement.
2. Mon API (pymongo) lit le nom du cluster dans l'URI et interroge le DNS : fiche SRV _mongodb._tcp.<cluster> → noms et port (27017) des serveurs, puis leurs adresses (application : DNS).
3. Sortie de l'Instance : TCP vers 27017 (transport) ; source = 195.154.151.205, destination = adresse d'un serveur Atlas (internet).
   Le paquet sort par l'interface de l'Instance, le réseau de Scaleway puis Internet (route par défaut : encadré 9.5 à 9.7).
4. Atlas, liste d'accès : l'adresse source 195.154.151.205 est autorisée en /32 → la connexion est acceptée.
5. Atlas, authentification : utilisateur watch-api-server et son mot de passe (dans l'URI), en lecture seule.
6. Atlas renvoie les annonces ; mon API les range en mémoire (cases) et écrit une ligne INFO dans le journal.
   Dès lors, plus aucun appel à Atlas : les requêtes lisent la mémoire.
Si l'étape 4 échoue : ServerSelectionTimeoutError dans journalctl -u watch-api, puis la relance par systemd.