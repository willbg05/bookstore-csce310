from flask import Flask, jsonify

from .controllers.books import books_bp
from .controllers.orders import orders_bp
from .controllers.manager import manager_bp


app = Flask(__name__)

app.register_blueprint(books_bp)
app.register_blueprint(orders_bp)
app.register_blueprint(manager_bp)