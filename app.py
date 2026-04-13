
from flask import Flask, render_template, request, jsonify
import random, string

app = Flask(__name__)

rooms = {}

def generate_room():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/create_room", methods=["POST"])
def create_room():
    room = generate_room()
    rooms[room] = {
        "players": 1,
        "secrets": {},
        "turn": None,
        "lives": {"p1":10, "p2":10}
    }
    return jsonify({"room": room, "player":"p1"})

@app.route("/join_room", methods=["POST"])
def join_room():
    code = request.json["room"]
    if code in rooms and rooms[code]["players"] < 2:
        rooms[code]["players"] += 1
        return jsonify({"status":"joined", "player":"p2"})
    return jsonify({"status":"failed"})

@app.route("/set_number", methods=["POST"])
def set_number():
    code = request.json["room"]
    player = request.json["player"]
    num = int(request.json["number"])

    if num < 1 or num > 100:
        return jsonify({"status":"invalid"})

    rooms[code]["secrets"][player] = num

    # start game when both players set numbers
    if len(rooms[code]["secrets"]) == 2:
        rooms[code]["turn"] = "p1"

    return jsonify({"status":"ok"})

@app.route("/guess", methods=["POST"])
def guess():
    code = request.json["room"]
    player = request.json["player"]
    guess = int(request.json["guess"])

    room = rooms[code]

    if room["turn"] != player:
        return jsonify({"result":"wait"})

    opponent = "p2" if player == "p1" else "p1"
    secret = room["secrets"][opponent]

    room["lives"][player] -= 1

    if guess < secret:
        result = "higher"
    elif guess > secret:
        result = "lower"
    else:
        result = "correct"

    # switch turn
    room["turn"] = opponent

    response = {
        "result": result,
        "lives": room["lives"][player],
        "turn": room["turn"]
    }

    if result == "correct":
        response["number"] = secret

    if room["lives"][player] <= 0:
        response["result"] = "lost"
        response["number"] = secret

    return jsonify(response)

if __name__ == "__main__":
    app.run()
