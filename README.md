# Smart Guided Troubleshooting

A FastAPI service that turns a device complaint into a step-by-step troubleshooting plan. It searches a bundled knowledge base, uses Gemini to structure the matching article, and looks up device settings links for eligible actions.

## Quick start

From the repository root, create a virtual environment with Python 3.11.

```sh
python -m venv .venv
```

Activate it with `.\.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux. Then install the dependencies.

```sh
python -m pip install -r requirements.txt
```

Create a `.env` file in the repository root and add your Gemini API key. Git ignores this file.

```dotenv
GEMINI_API_KEY=your_gemini_api_key
```

Start the local server.

```sh
python -m uvicorn app.api:app
```

The first startup downloads the `all-MiniLM-L6-v2` embedding model if it is missing from the local cache. The API uses `gemini-3.5-flash-lite` to generate plans for relevant queries that miss the response cache.

## Try the API

Open [Swagger UI](http://127.0.0.1:8000/docs), expand `POST /troubleshoot`, choose **Try it out**, and send this request.

```json
{
  "query": "My Galaxy phone screen is black"
}
```

- `POST /troubleshoot` returns the original query, a `response.contexts` list, and `meta` fields for latency and cache hits. Each context contains a goal, actions, and a retrieval score. Blank or low-confidence queries return an empty contexts list.
- `GET /health` returns the service status and the current number of cached plans.

Recent plans are cached in memory by query text after normalizing case and whitespace. The bundled [deeplink catalog](data/deeplinks.json) uses masked Bixby URLs as fixtures.

## Run the tests

```sh
python -m unittest discover -v
```

The regression suite uses mocked model calls and runs without a Gemini API key or an embedding-model download.
