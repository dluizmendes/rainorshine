# RainOrShine API

This project started as a simple FastAPI route and evolved into a weather-based decision endpoint using WeatherAPI.

WeatherAPI: https://www.weatherapi.com/

## What I did (step by step)

1. Created a basic FastAPI app structure in `main.py`.
2. Added a first `/mode/{mode}/{location}` route returning simple static decisions:
	- `rain` -> umbrella
	- `shine` -> sunscreen
3. Connected the app to WeatherAPI using `requests`.
4. Updated the route logic to use real weather data from the API response.
5. Applied status-code rules:
	- Rain mode: if chance of rain > 15% return `201`, else `200`.
	- Shine mode: if UV index > 3 return `200`, else `204`.
6. Kept the original route implementation commented in `main.py` for explanation/history.

## Current endpoint

- Method: `POST`
- Path: `/mode/{mode}/{location}`
- Valid modes: `rain`, `shine`

Examples:
- `POST /mode/rain/London`
- `POST /mode/shine/London`

## Requirements

Install only what is needed:

```bash
pip install fastapi uvicorn requests
```

## Local API key setup

To avoid committing secrets, this project loads the WeatherAPI key from a local file by default:

- file path: `secrets/api_key.txt`
- this file is ignored by git via `.gitignore`

Create the file with your own key:

```bash
mkdir -p secrets
echo "YOUR_WEATHER_API_KEY" > secrets/api_key.txt
```

The app also supports `API_KEY` environment variable as fallback (useful for CI/CD and cloud deploys).

## Run the app

```bash
uvicorn main:app --reload
```

Server runs at: `http://127.0.0.1:8000`

## Logging

Application logs are emitted in JSON format and split by stream:

- `stdout`: `INFO` and `WARNING`
- `stderr`: `ERROR` and above

Example log line:

```json
{"timestamp":"2026-03-07T18:57:20.824357+00:00","level":"INFO","message":"request_received mode=shine location=London"}
```

This format is container-friendly and works well with CloudWatch and centralized log collectors.

## Run with Docker

This project uses a simple Dockerfile based on `python:3.12-slim`.

Build image:

```bash
docker build -t rainorshine:latest .
```

Run container:

```bash
docker run --rm -p 8000:8000 --name rainorshine-api \
	-v "$(pwd)/secrets:/app/secrets:ro" \
	rainorshine:latest
```

The API will be available at: `http://127.0.0.1:8000`

Test with curl:

```bash
curl -i -X POST "http://127.0.0.1:8000/mode/rain/London"
curl -i -X POST "http://127.0.0.1:8000/mode/shine/London"
```

## Makefile commands

This project includes a `Makefile` with the main development commands:

- `make build`: build Docker image (`rainorshine:latest` by default)
- `make run`: run API locally with Uvicorn
- `make lint`: run Python syntax checks (`py_compile`)
- `make test`: run unit tests (`unittest`)
- `make stress-test`: run concurrent stress test against the API

Examples:

```bash
make build
make run
make lint
make test
make stress-test
```

You can override stress-test parameters:

```bash
make stress-test STRESS_REQUESTS=500 STRESS_CONCURRENCY=50 STRESS_MODE=shine STRESS_LOCATION=Lisbon
```

## Test with curl

```bash
curl -i -X POST "http://127.0.0.1:8000/mode/rain/London"
curl -i -X POST "http://127.0.0.1:8000/mode/shine/London"
curl -i -X POST "http://127.0.0.1:8000/mode/snow/London"
```

Expected behavior:
- `rain`: HTTP `201` when rain chance > 15, otherwise `200`
- `shine`: HTTP `200` when UV > 3, otherwise `204`
- invalid mode: HTTP `400`

## Notes

- This version uses `fastapi` + `requests` only.
- If location has spaces, encode it in URL (example: `New%20York`).

## Prompts I used so far

These are the main prompts used during development:

1. Main prompt:

```text
Based on the lines selected, update the routes to accomplish the following scenario:
- Create a route that only accepts a "mode" and "location". Ensure that we have error handling.
- In the case of receiving "rain" as mode, it should return:
  - rain > 15: http-code 201
  - otherwise: http-code 200
- In the case of receiving "shine" as mode, it should return:
  - if UV is > 3: http-code 200
  - otherwise: http-code 204
```

2. Prompt to create Docker setup:

```text
Create a Dockerfile for this FastAPI project with these requirements:
- Base image: python:3.12-slim
- Create and use /app as WORKDIR
- Create a non-root user named app
- Copy requirements.txt and install dependencies with pip --no-cache-dir
- Copy main.py to the container
- Expose port 8000
- Run the app with: uvicorn main:app --host 0.0.0.0 --port 8000
Also provide the docker build and docker run commands.
```

3.

```text
Create a full Makefile workflow for this FastAPI project (single-file app in main.py) with these targets:
- build: docker build -t rainorshine:latest .
- run: start API with uvicorn main:app --host 0.0.0.0 --port 8000
- lint: Python syntax validation for project files
- test: automated unit tests for route behavior
- stress-test: concurrent load test for POST /mode/{mode}/{location}

Requirements:
- Keep implementation compatible with current project structure (main.py at repo root)
- If test files do not exist, create them under tests/
- Mock external weather API calls in unit tests (no real HTTP in unit tests)
- Add a stress test script under scripts/ using requests
- Ensure Makefile variables allow overriding stress parameters (requests, concurrency, mode, location, timeout)
- Validate by running lint and tests
- Update README with a section documenting Makefile usage and examples
```


4.

```text
Create a github workflow to deploy this application to AWS Lambda, requesting the user to set up in the repository settings the api-key and access key, but also ensuring that in a production scenario its more interesting to use OIDC type of authentication. The versioning strategy is trunk-based, and we will have only 2 scenarios to simplify at first: 
- branch name starting with "feature/" -> will deliver to development environment
- branch "main" will deliver to production environment.
Also for security, the API_KEY should be declared in the repository environemnt as well. 
```

5.

```text
Update the main.py file to remove the hardcoded WeatherAPI key and load API_KEY from a local file that is not committed.

Requirements:
- Read API key from `secrets/api_key.txt` by default
- Add `secrets/api_key.txt` to `.gitignore`
- Keep an `API_KEY` environment variable fallback for CI/CD and cloud runtime
- Return a clear error when API key is missing
- Update README with local setup and Docker run example mounting `./secrets` into the container
```

6.

```text
Update the application logging to a minimal JSON format and route logs correctly to standard streams.

Requirements:
- Keep implementation simple with few lines
- Output logs as one-line JSON
- Send INFO/WARNING logs to stdout
- Send ERROR and above to stderr
- Keep compatibility with Docker/runtime log
```


## Final Considerations

The API was implemented in Python using FastAPI, chosen for its strong performance characteristics, simplicity, and mature ecosystem. FastAPI also enables rapid development while maintaining a lightweight runtime footprint, making it suitable for small stateless services like this one.

From an architectural perspective, the service was intentionally designed to be simple, stateless, and container-friendly, which allows it to scale horizontally without additional complexity. This design also aligns well with common cloud-native deployment patterns.

Since the application depends on an external Weather API, particular attention was given to resilience considerations. In a production environment, additional safeguards such as request timeouts, retry strategies, and potential response caching would help mitigate upstream latency or availability issues.

Basic stress testing was executed via the Makefile to simulate concurrent requests. In the provided scenario (running on a 16GB RAM machine), 200 requests were executed, with a small number of failures observed. These failures are likely related to upstream API variability rather than local service limitations. In a real-world environment, further load testing and tuning would be performed to better understand system limits and upstream behavior.

Observability was designed following container best practices: logs are emitted as structured output to standard streams (stdout/stderr), enabling easy integration with common observability platforms such as Loki, ELK, or Datadog without requiring application-level logging infrastructure.

Security considerations were also applied:
- The Weather API key is injected via environment variables during deployment.
- Secrets are never embedded in the source code or container image.
- The container runtime can easily be extended to run with a non-root user and minimal base image.

Regarding technology choice, while Python with FastAPI is well suited for this type of service, an alternative implementation in Go could also be evaluated if extremely high throughput or minimal runtime overhead were required. Both approaches would remain compatible with the same containerized deployment model.

During development, AI assistance (GPT-5.3 Codex via Copilot) was used as a productivity tool to accelerate repetitive tasks such as initial project scaffolding, Dockerfile generation, CI workflow creation, and test setup. All architectural decisions, code review, and final structure were validated manually to ensure correctness, clarity, and alignment with the assignment requirements.

Overall, the solution prioritizes operational simplicity, reproducibility, and cloud-native deployment patterns, making it suitable for continuous delivery and scalable infrastructure environments.

## Future Improvements

Potential improvements for a production-grade version include:

- Response caching to reduce dependency on the upstream weather API
- Rate limiting to prevent abuse
- Distributed tracing support
- Health and readiness endpoints
- Metrics exposure for request latency and error rates