import argparse
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests


def perform_request(base_url: str, mode: str, location: str, timeout: int) -> int:
    endpoint = f"{base_url.rstrip('/')}/mode/{mode}/{location}"
    response = requests.post(endpoint, timeout=timeout)
    return response.status_code


def run_stress_test(
    url: str,
    mode: str,
    location: str,
    total_requests: int,
    concurrency: int,
    timeout: int,
) -> None:
    started = time.perf_counter()
    status_counts = {}
    failures = 0

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [
            executor.submit(perform_request, url, mode, location, timeout)
            for _ in range(total_requests)
        ]
        for future in as_completed(futures):
            try:
                status = future.result()
                status_counts[status] = status_counts.get(status, 0) + 1
            except Exception:
                failures += 1

    elapsed = time.perf_counter() - started
    completed = sum(status_counts.values()) + failures
    success = sum(count for code, count in status_counts.items() if 200 <= code < 300)
    rps = completed / elapsed if elapsed > 0 else 0.0

    print("Stress test finished")
    print(f"Total requests: {total_requests}")
    print(f"Completed: {completed}")
    print(f"2xx responses: {success}")
    print(f"Failures: {failures}")
    print(f"Duration (s): {elapsed:.2f}")
    print(f"Requests/sec: {rps:.2f}")
    print("Status code distribution:")
    for code in sorted(status_counts):
        print(f"  {code}: {status_counts[code]}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Concurrent stress test for RainOrShine API")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Base API URL")
    parser.add_argument("--mode", default="rain", choices=["rain", "shine"], help="Mode to call")
    parser.add_argument("--location", default="London", help="Location path value")
    parser.add_argument("--requests", type=int, default=200, help="Total request count")
    parser.add_argument("--concurrency", type=int, default=20, help="Parallel workers")
    parser.add_argument("--timeout", type=int, default=10, help="Request timeout in seconds")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    run_stress_test(
        url=args.url,
        mode=args.mode,
        location=args.location,
        total_requests=args.requests,
        concurrency=args.concurrency,
        timeout=args.timeout,
    )


if __name__ == "__main__":
    main()
