import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.pipeline.troubleshooting_engine import TroubleshootingEngine
from app.cache.query_cache import QueryCache
from app.extraction.structure_extractor import (
    GEMINI_MODEL,
    GeminiConfigurationError,
    PlanExtractionError,
)


app = FastAPI(
    title="Smart Guided Troubleshooting Engine"
)


# Initialize once when the server starts
engine = TroubleshootingEngine()
cache = QueryCache()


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
    # 1. Check query cache
    # --------------------------------

    cached = cache.get(request.query)

    if cached is not None:

        latency_ms = round(
            (time.perf_counter() - start) * 1000,
            2
        )

        return {
            "query": request.query,
            "response": cached,
            "meta": {
                "latency_ms": latency_ms,
                "cache_hit": True,
                "cache_similarity": 1.0,
                "model": "query-cache",
                "cost_usd": 0.0
            }
        }

    # --------------------------------
    # 2. Cache miss → run engine
    # --------------------------------

    try:
        result = engine.troubleshoot(request.query)
    except GeminiConfigurationError as exc:
        raise HTTPException(status_code=503, detail="Troubleshooting is unavailable.") from exc
    except PlanExtractionError as exc:
        raise HTTPException(status_code=502, detail="Could not generate a troubleshooting plan.") from exc

    # --------------------------------
    # 3. Store result
    # --------------------------------

    matched = bool(result["contexts"])
    if matched:
        cache.set(request.query, result)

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
            "model": GEMINI_MODEL if matched else None,
            "cost_usd": 0.0
        }
    }
