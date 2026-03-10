from flask import request, jsonify


def register_b2c_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("b2c/", methods=["POST"])
    async def b2c():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.b2c(payload)
        return jsonify(result)