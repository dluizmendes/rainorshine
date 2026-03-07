PYTHON ?= python3
IMAGE ?= rainorshine:latest
HOST ?= 0.0.0.0
PORT ?= 8000
APP_MODULE ?= main:app

STRESS_URL ?= http://127.0.0.1:8000
STRESS_MODE ?= rain
STRESS_LOCATION ?= London
STRESS_REQUESTS ?= 200
STRESS_CONCURRENCY ?= 20
STRESS_TIMEOUT ?= 10

.PHONY: build run lint test stress-test

build:
	docker build -t $(IMAGE) .

run:
	$(PYTHON) -m uvicorn $(APP_MODULE) --host $(HOST) --port $(PORT)

lint:
	$(PYTHON) -m py_compile main.py tests/test_main.py scripts/stress_test.py

test:
	$(PYTHON) -m unittest discover -s tests -p "test_*.py" -v

stress-test:
	$(PYTHON) scripts/stress_test.py \
		--url $(STRESS_URL) \
		--mode $(STRESS_MODE) \
		--location $(STRESS_LOCATION) \
		--requests $(STRESS_REQUESTS) \
		--concurrency $(STRESS_CONCURRENCY) \
		--timeout $(STRESS_TIMEOUT)
