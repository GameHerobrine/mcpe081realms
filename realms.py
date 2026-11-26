from flask import Flask, request, abort
app = Flask(__name__)

"""
data should contain accessToken, clientToken and agent{name, version}
"""
@app.route("/refresh", methods=["POST"])
def refresh():
	if not request.is_json: abort(400)
	data = request.get_json()
	return {
		"accessToken": "cliffdiumware",
		"clientId": "1337666",
		"selectedProfile": {"id": "1337"},
		"name": "GameHerobrine"
	}


@app.route("/invalidate", methods=["POST"])
def invalidate():
	return {}
