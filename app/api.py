import time

from fastapi import FastAPI
from pydantic import BaseModel

from app.pipeline.troubleshooting_engine import TroubleshootingEngine
from app.cache.semantic_cache import SemanticCache


app = FastAPI(
    title="Smart Guided Troubleshooting Engine"
)


# Initialize once when the server starts
engine = TroubleshootingEngine()
cache = SemanticCache()


class TroubleshootRequest(BaseModel):
    query: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "cache_entries": cache.size()
    }


@app.post("/troubleshoot")
def troubleshoot(request: TroubleshootRequest):

    start = time.perf_counter()

    # --------------------------------
    # 1. Check semantic cache
    # --------------------------------

    cached = cache.get(request.query)

    if cached is not None:

        latency_ms = round(
            (time.perf_counter() - start) * 1000,
            2
        )

        return {
            "query": request.query,
            "response": cached["result"],
            "meta": {
                "latency_ms": latency_ms,
                "cache_hit": True,
                "cache_similarity": cached["similarity"],
                "model": "semantic-cache",
                "cost_usd": 0.0
            }
        }

    # --------------------------------
    # 2. Cache miss → run engine
    # --------------------------------

    result = engine.troubleshoot(
        request.query
    )

    # --------------------------------
    # 3. Store result
    # --------------------------------

    cache.set(
        request.query,
        result
    )

    latency_ms = round(
        (time.perf_counter() - start) * 1000,
        2
    )

    return {
        "query": request.query,
        "response": result,
        "meta": {
            "latency_ms": latency_ms,
            "cache_hit": False,
            "cache_similarity": None,
            "model": "gemini-3.5-flash-lite",
            "cost_usd": 0.0
        }
    }