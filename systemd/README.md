# watch-api.service

This unit file tells systemd how and when to run the API:
it starts it at every server boot and, since Restart is set to always, restarts it whenever it stops, unless it is stopped with systemctl stop.


## Lines to adapt on a new server
- User= : a dedicated service account, without sudo and never root, that can read the project folder and its .env file.
- WorkingDirectory= : the path to the project's root folder, the one that contains app.py.
- ExecStart= : the full path to flask inside the project's virtual environment (activate the .venv and run which flask), followed by --app app run --port 5001.


## Before installing

1. Clone the repository and go into the project folder.
2. Create the virtual environment: python3 -m venv .venv
3. Activate it: source .venv/bin/activate
4. Install the dependencies: pip install -r requirements.txt
5. Create the .env file in the project folder with your own MongoDB Atlas credentials.


## Install the service

/etc/systemd/system belongs to root, so every command below needs sudo.

1. Copy the unit file: sudo cp systemd/watch-api.service /etc/systemd/system/
2. Reload the unit files: sudo systemctl daemon-reload
3. Start it at every boot: sudo systemctl enable watch-api.service
4. Start it now: sudo systemctl start watch-api.service


## Check that it works

- systemctl status watch-api.service : Loaded shows enabled, Active shows active (running).
- curl http://localhost:5001/<one of your read routes> returns your data.
