"""Main application module for Simple Time Service.

This file is a copy of the previous `app/main.py` but placed under the
`simple_time_service` package so the package name is a valid Python identifier.
"""

from datetime import datetime, timezone
from flask import Flask, request, jsonify
import logging
import os
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Optionally enable ProxyFix to trust X-Forwarded-* headers from a reverse proxy.
# Enable by setting the environment variable `ENABLE_PROXY_FIX=1` (recommended
# when running behind a trusted reverse proxy/load-balancer).
if os.environ.get("ENABLE_PROXY_FIX", "0") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
    logger.info("ProxyFix enabled: trusting X-Forwarded-* headers (x_for=1,x_proto=1)")


def get_client_ip(req):
    """
    Figure out the real IP address of the visitor.
    """
    if req.remote_addr:
        return req.remote_addr

    xff = req.headers.get("X-Forwarded-For") or req.headers.get("X-Real-IP")
    if xff:
        return xff.split(",")[0].strip()

    return None


@app.errorhandler(500)
def handle_internal_error(e):
    response = {
        "error": "internal_server_error",
        "message": "Something went wrong on our side. Please try again.",
    }
    return jsonify(response), 500


@app.route("/", methods=["GET"])
def simple_time_service():
    try:
        timestamp = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        client_ip = get_client_ip(request)

        if client_ip is None:
            return jsonify({
                "error": "ip_not_available",
                "message": "Could not determine client IP address.",
            }), 502

        payload = {"timestamp": timestamp, "ip": client_ip}
        return jsonify(payload), 200

    except Exception as exc:
        logger.exception("Unexpected error in simple_time_service: %s", exc)
        return (
            jsonify({
                "error": "unexpected_error",
                "message": "An unexpected error occurred while processing your request.",
            }),
            500,
        )


@app.route("/health", methods=["GET"])
def health_check():
    return (
        jsonify({
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'),
            "service": "SimpleTimeService",
        }),
        200,
    )


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "not_found", "message": "The requested endpoint does not exist."}), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return (
        jsonify({
            "error": "method_not_allowed",
            "message": f"The {request.method} method is not allowed for this endpoint.",
        }),
        405,
    )


def create_app(port: int | None = None):
    startup_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if port:
        logger.info(
            "✓ SimpleTimeService started at %s and is listening on port %s",
            startup_time,
            port,
        )
    else:
        logger.info("✓ SimpleTimeService started at %s (port configured by server/ENV)", startup_time)
    return app
