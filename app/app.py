import os
import socket
import uuid
from datetime import datetime, timezone

from flask import Flask, request, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from pymongo.write_concern import WriteConcern

app = Flask(__name__)

client = MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=3000)
# a write counts as successful only when a majority of nodes has confirmed it
records = client["lab5"].get_collection(
    "records", write_concern=WriteConcern(w="majority")
)


@app.route("/time", methods=["GET"])
def get_time():
    # If your Lab 2/3 /time endpoint has another format, keep yours:
    # the only requirement is that "served_by" is in the response.
    return jsonify({
        "time": datetime.now(timezone.utc).isoformat(),
        "served_by": socket.gethostname(),
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "served_by": socket.gethostname()})


@app.route("/records", methods=["POST"])
def create_record():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("text"), str):
        return jsonify({"error": "field 'text' (string) is required"}), 400
    rec = {"_id": str(uuid.uuid4()), "text": data["text"]}
    try:
        records.insert_one(rec)
    except PyMongoError:
        return jsonify({"error": "storage unavailable"}), 503
    return jsonify({
        "id": rec["_id"],
        "text": rec["text"],
        "served_by": socket.gethostname(),
    }), 201


@app.route("/records/<rec_id>", methods=["GET"])
def get_record(rec_id):
    try:
        rec = records.find_one({"_id": rec_id})
    except PyMongoError:
        return jsonify({"error": "storage unavailable"}), 503
    if rec is None:
        return jsonify({"error": "record not found"}), 404
    return jsonify({
        "id": rec["_id"],
        "text": rec["text"],
        "served_by": socket.gethostname(),
    }), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
