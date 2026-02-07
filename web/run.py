"""Entry point: launch the Verba web server."""

import os

import uvicorn

from web.app import create_app

app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "web.run:app",
        host="0.0.0.0",
        port=30319,
        reload=True,
        ssl_certfile=os.environ.get("SSL_CERTFILE"),
        ssl_keyfile=os.environ.get("SSL_KEYFILE"),
    )
