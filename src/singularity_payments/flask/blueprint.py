from flask import Blueprint


def create_blueprint():
    return Blueprint("mpesa", __name__)