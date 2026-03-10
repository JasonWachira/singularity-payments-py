from flask import request, jsonify


def register_stk_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("stk-push/", methods=["POST"])
    async def stk_push():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.stkPush(payload)
        return jsonify(result)

    @mpesa_bp.route("stk-query/", methods=["POST"])
    async def stk_query():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.stkQuery(payload)
        return jsonify(result)