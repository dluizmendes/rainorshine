from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import JSONResponse
from datetime import datetime, timezone
import json
import logging
import os
from pathlib import Path
import sys
import requests

# start of the application
app = FastAPI()

# environment variables
URL = "http://api.weatherapi.com/v1/forecast.json"
API_KEY_FILE = Path(os.getenv("API_KEY_FILE", "secrets/api_key.txt"))


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "level": record.levelname,
                "message": record.getMessage(),
            },
            ensure_ascii=True,
        )


formatter = JsonFormatter()
out = logging.StreamHandler(sys.stdout)
out.setLevel(logging.INFO)
out.addFilter(lambda r: r.levelno < logging.ERROR)
out.setFormatter(formatter)
err = logging.StreamHandler(sys.stderr)
err.setLevel(logging.ERROR)
err.setFormatter(formatter)
logger = logging.getLogger("rainorshine")
logger.setLevel(logging.INFO)
logger.handlers = [out, err]
logger.propagate = False


def load_api_key() -> str:
    # Prefer a local file for developer workflow. If missing, fallback to env var for CI/CD.
    if API_KEY_FILE.exists():
        return API_KEY_FILE.read_text(encoding="utf-8").strip()
    return os.getenv("API_KEY", "")

# used fastapi to create an endpoint that takes in a mode and location, then makes a request to 
# the weather api and returns a decision based on the mode and weather data

@app.post("/mode/{mode}/{location}")
def mode(mode: str, location: str):
    logger.info("request_received mode=%s location=%s", mode, location)
    mode = mode.lower()
    if mode not in {"rain", "shine"}:
        logger.warning("invalid_mode mode=%s location=%s", mode, location)
        raise HTTPException(status_code=400, detail="mode must be rain or shine")

    api_key = load_api_key()
    if not api_key:
        logger.error("missing_api_key_configuration")
        raise HTTPException(status_code=500, detail="missing API_KEY configuration")

    data = requests.get(
        URL,
        params={"key": api_key, "q": location, "days": 1, "aqi": "no", "alerts": "no"}, # hardcoded day=1 for the current day, could be dynamically
        timeout=10,
    ).json()

    if "error" in data:
        logger.warning("weather_api_error location=%s", location)
        raise HTTPException(status_code=502, detail=data["error"].get("message", "weather api error"))

    day = data["forecast"]["forecastday"][0]["day"]
    rain = float(day.get("daily_chance_of_rain", 0))
    uv = float(day.get("uv", 0))

    if mode == "rain":
        logger.info("rain_mode_result location=%s rain=%s", location, rain)
        return JSONResponse(
            status_code=201 if rain > 15 else 200,
            content={"mode": mode, "location": location, "chance_of_rain": rain},
        )
    if uv > 3:
        logger.info("shine_mode_result location=%s uv=%s", location, uv)
        return {"mode": mode, "location": location, "uv_index": uv}
    logger.info("shine_mode_no_content location=%s uv=%s", location, uv)
    return Response(status_code=204)


# Draft of first iteration of what I wanted to build, keeping for reference and explanation if necessary:

# from fastapi import FastAPI
# import datetime as dt
# import requests
#
# BASE_URL = "http://api.weatherapi.com/v1/forecast.json?key="
# API_KEY = "my_key"
# CITY = "London"
# DAYS = 1
#
# url = BASE_URL + API_KEY + "&q=" + CITY + "&days=" + str(DAYS) + "&aqi=no&alerts=no"
#
# app = FastAPI()
#
# @app.post("/mode/{mode}/{location}")
# def mode(mode: str, location: str):
#     if mode == "rain":
#         return {"mode": mode, "location": location, "decision": "umbrella"}
#     elif mode == "shine":
#         return {"mode": mode, "location": location, "decision": "sunscreen"}
#     else:
#         return {"mode": mode, "location": location, "decision": "unknown"}