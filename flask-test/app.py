from flask import Flask
from dotenv import load_dotenv
import os
from singularity_payments.flask import create_mpesa_flask

load_dotenv()
app = Flask(__name__)

config = {
    "consumerKey": os.environ["MPESA_CONSUMER_KEY"],
    "consumerSecret": os.environ["MPESA_CONSUMER_SECRET"],
    "passkey": os.environ["MPESA_PASSKEY"],
    "shortcode": os.environ["MPESA_SHORTCODE"],
    "callbackUrl": os.environ["MPESA_CALLBACK_URL"],
}

create_mpesa_flask(app, config)

if __name__ == "__main__":
    app.run(debug=True)

