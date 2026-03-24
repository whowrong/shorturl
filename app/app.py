import time
import logging

from flask import Flask, request, jsonify, redirect
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from config import Config
from db import redis_client, get_db, wait_for_db, init_db
from utils import generate_short_code
from metrics import URLS_CREATED, REDIRECTS_TOTAL, REQUEST_LATENCY

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Flask app
# ---------------------------------------------------------------------------
app = Flask(__name__)


@app.before_request
def _start_timer():
    request._start_time = time.time()


@app.after_request
def _record_latency(response):
    if hasattr(request, "_start_time"):
        elapsed = time.time() - request._start_time
        endpoint = request.endpoint or "unknown"
        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=endpoint,
            status=response.status_code,
        ).observe(elapsed)
    return response


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.route("/health")
def health():
    """Health check for Docker / load balancer."""
    checks = {"mysql": "ok", "redis": "ok"}
    status = 200

    try:
        conn = get_db()
        conn.ping()
        conn.close()
    except Exception as e:
        checks["mysql"] = str(e)
        status = 503

    try:
        redis_client.ping()
    except Exception as e:
        checks["redis"] = str(e)
        status = 503

    return jsonify({"status": "healthy" if status == 200 else "unhealthy", "checks": checks}), status


# ---------------------------------------------------------------------------
# Prometheus metrics
# ---------------------------------------------------------------------------
@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


# ---------------------------------------------------------------------------
# API: create short URL
# ---------------------------------------------------------------------------
@app.route("/api/shorten", methods=["POST"])
def shorten():
    data = request.get_json(silent=True) or {}
    original_url = data.get("url", "").strip()

    if not original_url:
        return jsonify({"error": "url is required"}), 400

    if not original_url.startswith(("http://", "https://")):
        return jsonify({"error": "url must start with http:// or https://"}), 400

    # Generate unique short code
    conn = get_db()
    try:
        for _ in range(10):
            code = generate_short_code()
            with conn.cursor() as cur:
                try:
                    cur.execute(
                        "INSERT INTO urls (short_code, original_url) VALUES (%s, %s)",
                        (code, original_url),
                    )
                    break
                except Exception:
                    continue
        else:
            return jsonify({"error": "failed to generate unique code"}), 500
    finally:
        conn.close()

    # Cache in Redis
    redis_client.setex(f"url:{code}", Config.CACHE_TTL, original_url)

    URLS_CREATED.inc()
    logger.info("Created short URL: %s -> %s", code, original_url)

    return jsonify({
        "short_code": code,
        "short_url": f"{Config.BASE_URL}/{code}",
        "original_url": original_url,
    }), 201


# ---------------------------------------------------------------------------
# Redirect
# ---------------------------------------------------------------------------
@app.route("/<short_code>")
def redirect_to_url(short_code):
    # Try Redis cache first
    original_url = redis_client.get(f"url:{short_code}")

    if not original_url:
        # Fallback to MySQL
        conn = get_db()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, original_url FROM urls WHERE short_code = %s",
                    (short_code,),
                )
                row = cur.fetchone()
        finally:
            conn.close()

        if not row:
            return jsonify({"error": "short URL not found"}), 404

        original_url = row["original_url"]
        # Refill cache
        redis_client.setex(f"url:{short_code}", Config.CACHE_TTL, original_url)

    # Record visit asynchronously (simple sync insert here for clarity)
    _record_visit(short_code)
    REDIRECTS_TOTAL.labels(short_code=short_code).inc()

    return redirect(original_url, code=302)


def _record_visit(short_code):
    """Insert a visit record."""
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM urls WHERE short_code = %s", (short_code,))
            row = cur.fetchone()
            if row:
                cur.execute(
                    "INSERT INTO visits (url_id, ip, user_agent, referer) VALUES (%s, %s, %s, %s)",
                    (
                        row["id"],
                        request.remote_addr or "",
                        request.headers.get("User-Agent", "")[:512],
                        request.headers.get("Referer", "")[:512],
                    ),
                )
        conn.close()
    except Exception as e:
        logger.warning("Failed to record visit: %s", e)


# ---------------------------------------------------------------------------
# API: URL statistics
# ---------------------------------------------------------------------------
@app.route("/api/stats/<short_code>")
def stats(short_code):
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, short_code, original_url, created_at FROM urls WHERE short_code = %s",
                (short_code,),
            )
            url_row = cur.fetchone()

            if not url_row:
                return jsonify({"error": "not found"}), 404

            # Total visits
            cur.execute(
                "SELECT COUNT(*) AS total FROM visits WHERE url_id = %s",
                (url_row["id"],),
            )
            total = cur.fetchone()["total"]

            # Recent 24h visits
            cur.execute(
                "SELECT COUNT(*) AS recent FROM visits WHERE url_id = %s AND visited_at > NOW() - INTERVAL 1 DAY",
                (url_row["id"],),
            )
            recent = cur.fetchone()["recent"]

            # Convert datetime to string for JSON serialization
            url_row["created_at"] = url_row["created_at"].isoformat() if url_row["created_at"] else None
    finally:
        conn.close()

    return jsonify({
        "short_code": url_row["short_code"],
        "original_url": url_row["original_url"],
        "created_at": url_row["created_at"],
        "visits_total": total,
        "visits_24h": recent,
    })


# ---------------------------------------------------------------------------
# API: list all URLs (paginated)
# ---------------------------------------------------------------------------
@app.route("/api/urls")
def list_urls():
    page = max(int(request.args.get("page", 1)), 1)
    size = min(int(request.args.get("size", 20)), 100)
    offset = (page - 1) * size

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total FROM urls")
            total = cur.fetchone()["total"]

            cur.execute(
                "SELECT short_code, original_url, created_at FROM urls ORDER BY id DESC LIMIT %s OFFSET %s",
                (size, offset),
            )
            rows = cur.fetchall()
            for row in rows:
                row["created_at"] = row["created_at"].isoformat() if row["created_at"] else None
                row["short_url"] = f"{Config.BASE_URL}/{row['short_code']}"
    finally:
        conn.close()

    return jsonify({
        "total": total,
        "page": page,
        "size": size,
        "items": rows,
    })


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
def create_app():
    """Initialize database and return the Flask app."""
    wait_for_db()
    init_db()
    return app


if __name__ == "__main__":
    create_app()
    app.run(host=Config.APP_HOST, port=Config.APP_PORT, debug=False)
