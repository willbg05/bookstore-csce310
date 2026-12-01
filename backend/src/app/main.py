from flask import jsonify

from .auth import require_user_id


@app.get("/api/me")
def current_user():
    return jsonify(user_id=require_user_id())