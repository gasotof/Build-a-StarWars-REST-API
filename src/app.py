"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""

import os
from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Pokemon, Favorite

app = Flask(__name__)
app.url_map.strict_slashes = False

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

db_url = os.getenv("DATABASE_URL")

if db_url:
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url.replace(
        "postgres://", "postgresql://"
    )
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH}"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
Migrate(app, db)
CORS(app)
setup_admin(app)

@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

@app.route("/")
def sitemap():
    return generate_sitemap(app)

@app.route("/pokemon", methods=["GET"])
def get_all_pokemon():
    pokemon = Pokemon.query.all()
    return jsonify([p.serialize() for p in pokemon]), 200

@app.route("/pokemon/<int:pokemon_id>", methods=["GET"])
def get_single_pokemon(pokemon_id):
    pokemon = Pokemon.query.get(pokemon_id)
    if not pokemon:
        return jsonify({"msg": "Pokemon not found"}), 404
    return jsonify(pokemon.serialize()), 200

@app.route("/users", methods=["GET"])
def get_all_users():
    users = User.query.all()
    return jsonify([u.serialize() for u in users]), 200

@app.route("/users/<int:user_id>/favorites", methods=["GET"])
def get_user_favorites(user_id):
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    return jsonify([f.serialize() for f in favorites]), 200

@app.route("/favorite/pokemon/<int:pokemon_id>", methods=["POST"])
def add_favorite_pokemon(pokemon_id):
    user_id = request.json.get("user_id")

    if not user_id:
        return jsonify({"msg": "user_id is required"}), 400

    pokemon = Pokemon.query.get(pokemon_id)
    if not pokemon:
        return jsonify({"msg": "Pokemon not found"}), 404

    existing = Favorite.query.filter_by(
        user_id=user_id,
        pokemon_id=pokemon_id
    ).first()

    if existing:
        return jsonify({"msg": "Pokemon already in favorites"}), 400

    new_favorite = Favorite(
        user_id=user_id,
        pokemon_id=pokemon_id
    )

    db.session.add(new_favorite)
    db.session.commit()

    return jsonify({"msg": "Favorite added"}), 201

@app.route("/favorite/pokemon/<int:pokemon_id>", methods=["DELETE"])
def delete_favorite_pokemon(pokemon_id):
    user_id = request.json.get("user_id")

    if not user_id:
        return jsonify({"msg": "user_id is required"}), 400

    favorite = Favorite.query.filter_by(
        user_id=user_id,
        pokemon_id=pokemon_id
    ).first()

    if not favorite:
        return jsonify({"msg": "Favorite not found"}), 404

    db.session.delete(favorite)
    db.session.commit()

    return jsonify({"msg": "Favorite deleted"}), 200

if __name__ == "__main__":
    PORT = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=PORT, debug=False)