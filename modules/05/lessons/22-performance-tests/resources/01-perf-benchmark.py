MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 22: Performance tests
Resource: perf/benchmark.py
Purpose: Run a documented, closed-loop prediction workload and save request timing, successful throughput, and one service process’s resource observations.

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import psutil


def percentile(sorted_values, fraction):
    if not sorted_values:
        return None
    return sorted_values[max(0, math.ceil(fraction * len(sorted_values)) - 1)]


def cpu_seconds(process):
    times = process.cpu_times()
    return times.user + times.system


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', required=True)
    parser.add_argument('--payload', type=Path, required=True)
    parser.add_argument('--service-pid', type=int, required=True)
    parser.add_argument('--artifact-id', required=True)
    parser.add_argument('--requests', type=int, default=240)
    parser.add_argument('--concurrency', type=int, default=4)
    parser.add_argument('--warmup', type=int, default=20)
    parser.add_argument('--timeout', type=float, default=5.0)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.requests < 1 or args.concurrency < 1 or args.warmup < 0 or args.timeout <= 0:
        parser.error('requests and concurrency must be positive; warmup cannot be negative; timeout must be positive')

    raw = args.payload.read_bytes()
    json.loads(raw)  # Check that the selected fixture is JSON.
    payload_hash = hashlib.sha256(raw).hexdigest()
    process = psutil.Process(args.service_pid)
    process_create_time = process.create_time()
    rss_samples = []
    sample_errors = []
    stop_sampling = threading.Event()

    def one_request():
        request = urllib.request.Request(
            args.url,
            data=raw,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        started = time.perf_counter_ns()
        try:
            with urllib.request.urlopen(request, timeout=args.timeout) as response:
                response.read()
                status = response.status
            ok = 200 <= status < 300
        except urllib.error.HTTPError as exc:
            exc.close()
            ok = False
        except (urllib.error.URLError, TimeoutError, OSError):
            ok = False
        duration_ms = (time.perf_counter_ns() - started) / 1_000_000
        return ok, duration_ms

    for _ in range(args.warmup):
        ok, _ = one_request()
        if not ok:
            raise SystemExit('Warm-up did not complete successfully; measured run was not started.')

    def sample_memory():
        while not stop_sampling.is_set():
            try:
                rss_samples.append(process.memory_info().rss)
            except (psutil.NoSuchProcess, psutil.AccessDenied) as exc:
                sample_errors.append(str(exc))
                return
            stop_sampling.wait(0.05)

    started_utc = datetime.now(timezone.utc).isoformat()
    cpu_before = cpu_seconds(process)
    sampler = threading.Thread(target=sample_memory, daemon=True)
    sampler.start()
    wall_start = time.perf_counter_ns()
    try:
        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            results = list(pool.map(lambda _: one_request(), range(args.requests)))
    finally:
        wall_end = time.perf_counter_ns()
        stop_sampling.set()
        sampler.join()
    if sample_errors or not rss_samples or process.create_time() != process_create_time:
        raise SystemExit('Serving-process resource sampling did not complete for the selected process.')
    rss_samples.append(process.memory_info().rss)
    cpu_after = cpu_seconds(process)
    elapsed_s = (wall_end - wall_start) / 1_000_000_000
    successful_ms = sorted(duration for ok, duration in results if ok)
    successes = len(successful_ms)
    record = {
        'started_utc': started_utc,
        'artifact_id': args.artifact_id,
        'endpoint': args.url,
        'request_fixture': str(args.payload),
        'request_sha256': payload_hash,
        'measured_requests': args.requests,
        'concurrency': args.concurrency,
        'warmup_requests': args.warmup,
        'timeout_s': args.timeout,
        'client_machine': platform.platform(),
        'client_python': sys.version.split()[0],
        'client_logical_cpus': os.cpu_count(),
        'service_pid': args.service_pid,
        'service_process_created_unix_s': process_create_time,
        'resource_scope': 'selected serving process only',
        'memory_sample_interval_s': 0.05,
        'successful_responses': successes,
        'other_responses': len(results) - successes,
        'elapsed_s': round(elapsed_s, 4),
        'successful_requests_per_s': round(successes / elapsed_s, 3),
        'latency_success_ms': {
            'median': round(percentile(successful_ms, 0.50), 3) if successes else None,
            'p95': round(percentile(successful_ms, 0.95), 3) if successes else None,
            'slowest': round(successful_ms[-1], 3) if successes else None,
        },
        'average_service_cpu_percent_of_one_core': round(
            max(0.0, cpu_after - cpu_before) / elapsed_s * 100, 2
        ),
        'sampled_peak_service_rss_mib': round(max(rss_samples) / (1024 * 1024), 2),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()


Verified course plan date: 2026-11-04