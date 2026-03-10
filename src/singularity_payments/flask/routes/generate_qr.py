from flask import request, jsonify


def register_generate_qr_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.route("generate-qr/", methods=["POST"])
    async def generate_qr():
        payload = request.get_json()
        if not payload:
            return jsonify({"error": "Invalid JSON body"}), 400
        result = await mpesa_client.generateDynamicQR(payload)
        return jsonify(result)