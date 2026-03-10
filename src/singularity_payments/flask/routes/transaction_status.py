from flask import request, jsonify


def register_transaction_status_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("transaction-status/", methods=["POST"])
    async def transaction_status():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.transaction_status(payload)
        return jsonify(result)