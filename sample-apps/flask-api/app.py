from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory store (no database — this is a sample/demo app)
items = [
    {"id": 1, "name": "Widget", "price": 9.99},
    {"id": 2, "name": "Gadget", "price": 24.99},
]
next_id = 3


@app.route("/health")
def health():
    return jsonify({"status": "ok", "app": "flask-api"})


@app.route("/items", methods=["GET"])
def get_items():
    return jsonify(items)


@app.route("/items/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    return jsonify(item)


@app.route("/items", methods=["POST"])
def create_item():
    global next_id
    data = request.get_json()
    if not data or "name" not in data or "price" not in data:
        return jsonify({"error": "name and price required"}), 400
    item = {"id": next_id, "name": data["name"], "price": data["price"]}
    next_id += 1
    items.append(item)
    return jsonify(item), 201


@app.route("/items/<int:item_id>", methods=["PUT"])
def update_item(item_id):
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    data = request.get_json()
    if "name" in data:
        item["name"] = data["name"]
    if "price" in data:
        item["price"] = data["price"]
    return jsonify(item)


@app.route("/items/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    global items
    original_len = len(items)
    items = [i for i in items if i["id"] != item_id]
    if len(items) == original_len:
        return jsonify({"error": "Item not found"}), 404
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
