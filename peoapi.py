from flask import Flask, abort, request
import base64
import secrets
app = Flask(__name__)
serverId = 0
def _servId():
	global serverId
	return (serverId := serverId + 1)
class Server:
	def __init__(t, ip, port, name, open, owner, maxPlayers, type):
		t.ip = ip
		t.port = port
		t.id = _servId()
		t.name = name
		t.open = open
		t.owner = owner
		t.maxPlayers = maxPlayers
		t.type = type
		t.invited = set()
		t.playersOnline = []
	def obj(t, user):
		return {
			"serverId": t.id,
			"name": t.name,
			"open": t.open,
			"ownerName": t.owner,
			"myWorld": t.owner == user,
			"maxNrPlayers": t.maxPlayers,
			"type": t.type,
			"playerNames": t.playersOnline,
			"invited": sorted(t.invited)
		}
	def invite(t, p):
		t.invited.add(p)
	def uninvite(t, p):
		t.invited.remove(p)
	def isinvited(t, p):
		return p in t.invited
def add_server(serv):
	global SERVERS
	SERVERS[str(serv.id)] = serv
def parse_cookie(req, onError=lambda:abort(400)):
	try:
		cookie = req.headers["Cookie"]
	except KeyError:
		onError()
		return
	arr = cookie.split(";")
	ret = {}
	for e in arr:
		a = e.split("=")
		if(len(a) == 2): ret[a[0].strip()] = a[1].strip()
	return ret

SERVERS = {}
add_server(Server("nostalgiape.ddns.net", 19132, "NostagiaPE", True, "eqozqq", 30, "survival"))


@app.route("/info/status")
def get_status():
	return {
		"buyServerEnabled": True,
		"createServerEnabled": True,
		"serviceEnabled": True
	}

#should be invoked every 10 seconds by mcpe
@app.route("/server/list")
def get_server_list():
	global SERVERS
	cookie = parse_cookie(request)
	return [s.obj(cookie["user"]) for s in SERVERS.values()]

@app.route("/server/<id>/join", methods=["POST"])
def server_join(id):
	global SERVERS
	if(not id in SERVERS):
		abort(404)
	
	serv = SERVERS[id]
	return {
		"ip": serv.ip,
		"port": serv.port,
		"key": base64.b64encode(secrets.token_bytes(32)).decode("UTF-8") #the key should be aes base64 encoded thingy - no idea do u have to generate it every request or not
	}

@app.route("/server/<id>/open", methods=["PUT"])
def server_open(id):
	if(not id in SERVERS):
		abort(404)

	#TODO: perform check can a player actually manage the server
	serv = SERVERS[id]
	serv.open = True
	return {}
@app.route("/server/<id>/close", methods=["PUT"])
def server_close(id):
	if(not id in SERVERS):
		abort(404)

	#TODO: perform check can a player actually manage the server
	serv = SERVERS[id]
	serv.open = False
	return {}

@app.route("/server/<id>", methods=["PUT"])
def server_manage(id):
	if(not id in SERVERS):
		abort(404)

	if (name := request.args.get("name")) is None: abort(400)

	#TODO: perform check can a player actually manage the server
	serv = SERVERS[id]
	serv.name = request.args.get("name")
	return {}

@app.route("/server/<id>/whitelist/<username>", methods=["POST"])
def invite_player(id, username):
	if(not id in SERVERS):
		abort(404)
	#TODO: perform check can a player actually manage the server
	serv = SERVERS[id]
	if(not serv.isinvited(username)):
		serv.invite(username)
	return username

@app.route("/server/<id>/whitelist/<username>", methods=["DELETE"])
def delete_player(id, username):
	if(not id in SERVERS):
		abort(404)
	#TODO: perform check can a player actually manage the server
	serv = SERVERS[id]

	if(serv.isinvited(username)):
		serv.uninvite(username)
		return username
	else:
		abort(404)
@app.route("/server/create", methods=["POST"])
def server_create(): #on error = displays Found no open server slots. to client
	cookie = parse_cookie(request)

	if (name := request.args.get("name")) is None: abort(400)
	if (type := request.args.get("type")) is None: abort(400) #either 'creative' or 'survival'
	if (seed := request.args.get("seed")) is None: abort(400)

	##/server/create?name=%&type=%&seed=%
	#sid: token:cliff1:cliff3 user:cliff4 version:0.8.1
	#(invoked as nativeLoginData(cliff1, cliff2, cliff3, cliff4) from java i think)


	add_server(Server("freecliff.ddns.net", 19132, name, True, cookie["user"], 10, type))
	return {}
@app.route("/server/<id>/recreate", methods=["PUT"])
def server_recreate(id):
	if(not id in SERVERS):
		abort(404)
	if (name := request.args.get("name")) is None: abort(400)
	if (type := request.args.get("type")) is None: abort(400) #either 'creative' or 'survival'
	if (seed := request.args.get("seed")) is None: abort(400)

	#TODO: perform check can a player actually manage the server
	serv = SERVERS[id]
	serv.name = name
	return {}