from prometheus_client import Counter, Histogram

# How many short URLs have been created
URLS_CREATED = Counter(
    "shorturl_urls_created_total",
    "Total number of short URLs created",
)

# How many redirects have been served
REDIRECTS_TOTAL = Counter(
    "shorturl_redirects_total",
    "Total number of redirects served",
    ["short_code"],
)

# HTTP request latency
REQUEST_LATENCY = Histogram(
    "shorturl_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint", "status"],
)
