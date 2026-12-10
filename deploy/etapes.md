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
