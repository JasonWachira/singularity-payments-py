from inspect import isawaitable

from flask import abort, request, jsonify


async def _run(fn, value):
    if fn:
        result = fn(value)
        if isawaitable(result):
            await result


def register_callback_routes(mpesa_bp, mpesa_client):

    @mpesa_bp.before_request
    def check_source_ip():
        if not mpesa_client.callbackHandler.validate_callback_ip(request.remote_addr):
            abort(403)

    @mpesa_bp.route("callback/", methods=["POST"])
    async def stk_callback():
        data = request.get_json()
        await mpesa_client.callbackHandler.handle_callback(data, request.remote_addr)
        return jsonify({"Result code": 0, "Result desc": "Accepted"})

    @mpesa_bp.route("c2b-validation/", methods=["POST"])
    async def c2b_validation():
        data = request.get_json()
        is_valid = await mpesa_client.callbackHandler.handle_c2b_validation(data)
        return jsonify(mpesa_client.callbackHandler.create_callback_response(is_valid))

    @mpesa_bp.route("c2b-confirmation/", methods=["POST"])
    async def c2b_confirmation():
        data = request.get_json()
        await mpesa_client.callbackHandler.handle_c2b_confirmation(data)
        return jsonify(mpesa_client.callbackHandler.create_callback_response())

    @mpesa_bp.route("b2c-result/", methods=["POST"])
    async def b2c_result():
        data = request.get_json()
        parsed = mpesa_client.callbackHandler.parse_b2c_callback(data)
        await _run(mpesa_client.callbackHandler.on_b2c_result, parsed)
        return jsonify(mpesa_client.callbackHandler.create_callback_response())

    @mpesa_bp.route("b2b-result/", methods=["POST"])
    async def b2b_result():
        data = request.get_json()
        parsed = mpesa_client.callbackHandler.parse_b2b_callback(data)
        await _run(mpesa_client.callbackHandler.on_b2b_result, parsed)
        return jsonify(mpesa_client.callbackHandler.create_callback_response())

    @mpesa_bp.route("balance-result/", methods=["POST"])
    async def balance():
        data = request.get_json()
        parsed = mpesa_client.callbackHandler.parse_account_balance_callback(data)
        await _run(mpesa_client.callbackHandler.on_account_balance, parsed)
        return jsonify(mpesa_client.callbackHandler.create_callback_response())

    @mpesa_bp.route("transaction-status-result/", methods=["POST"])
    async def transaction():
        data = request.get_json()
        parsed = mpesa_client.callbackHandler.parse_transaction_status_callback(data)
        await _run(mpesa_client.callbackHandler.on_transaction_status, parsed)
        return jsonify(mpesa_client.callbackHandler.create_callback_response())

    @mpesa_bp.route("reversal-result/", methods=["POST"])
    async def reverse():
        data = request.get_json()
        parsed = mpesa_client.callbackHandler.parse_reversal_callback(data)
        await _run(mpesa_client.callbackHandler.on_reversal, parsed)
        return jsonify(mpesa_client.callbackHandler.create_callback_response())