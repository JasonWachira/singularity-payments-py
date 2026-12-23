from singularity_payments.core.mpesa.client.mpesa_client import MpesaClient
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def main():
    callback_base = os.environ["MPESA_CALLBACK_URL"]

    client = MpesaClient(
        config={
            "consumerKey": os.environ["MPESA_CONSUMER_KEY"],
            "consumerSecret": os.environ["MPESA_CONSUMER_SECRET"],
            "passkey": os.environ["MPESA_PASSKEY"],
            "shortcode": os.environ["MPESA_SHORTCODE"],
            "environment": "sandbox",
            "callbackUrl": f"{callback_base}/callback",
        },
        options={
            "requestTimeout": 30000,
            "rateLimitOptions": {
                "enabled": True,
                "maxRequests": 100,
                "windowMs": 60000,
            },
        },
    )

    response = await client.stkPush({
       "amount": 1,
       "phoneNumber": "254700000000",
       "transactionDesc" : "Payment",
       "accountReference" : "Payment"
    })
    print(client.config['callbackUrl'])
    print("STK Push Response:")
    print(response)

    await client.destroy()

if __name__ == "__main__":
    asyncio.run(main())
