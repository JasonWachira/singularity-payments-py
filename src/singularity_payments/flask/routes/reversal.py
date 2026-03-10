from flask import request, jsonify


def register_reversal_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("reversal/", methods=["POST"])
    async def reversal():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.reversal(payload)
        return jsonify(result)