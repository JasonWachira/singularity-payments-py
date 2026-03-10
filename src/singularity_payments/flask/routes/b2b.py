from flask import request, jsonify


def register_b2b_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("b2b/", methods=["POST"])
    async def b2b():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.b2b(payload)
        return jsonify(result)