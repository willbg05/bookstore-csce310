from flask import Flask, jsonify

from .controllers.books import books_bp
from .controllers.orders import orders_bp

from .auth import require_user_id


app = Flask(__name__)

app.register_blueprint(books_bp)
app.register_blueprint(orders_bp)

@app.get("/api/me")
def current_user():
    return jsonify(user_id=require_user_id())