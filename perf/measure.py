import json
import sys
import time
import tracemalloc
from pathlib import Path

from app.orders import parse_orders


SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m perf.measure <output.json>")

    latencies = []
    tracemalloc.start()
    for _ in range(200):
        start = time.perf_counter()
        parse_orders(SAMPLE)
        latencies.append((time.perf_counter() - start) * 1000)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    latencies.sort()
    metrics = {
        "p95_ms": latencies[int(0.95 * 200) - 1],
        "p99_ms": latencies[int(0.99 * 200) - 1],
        "peak_mem_kb": peak_bytes / 1024,
    }
    Path(sys.argv[1]).write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
