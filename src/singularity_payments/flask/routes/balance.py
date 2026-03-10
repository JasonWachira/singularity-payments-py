from flask import request, jsonify


def register_balance_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("account-balance/", methods=["POST"])
    async def account_balance():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.accountBalance(payload)
        return jsonify(result)