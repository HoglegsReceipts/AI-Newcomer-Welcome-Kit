"""Repeat prompts against an explicitly selected local command; emit JSONL."""
import argparse
import hashlib
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path


def execute(prompt, command, timeout):
    started = time.perf_counter()
    record = {"timestamp": datetime.now(timezone.utc).isoformat(),
              "input_sha256": hashlib.sha256(prompt.encode()).hexdigest()}
    try:
        run = subprocess.run(command, input=prompt, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=timeout, check=False)
        record.update(status="ok" if run.returncode == 0 else "error",
                      exit_code=run.returncode, output=run.stdout)
    except subprocess.TimeoutExpired:
        record.update(status="timeout", exit_code=None, output="")
    except OSError as e:
        record.update(status="launch_error", exit_code=None, output="", error_type=type(e).__name__)
    record["latency_ms"] = (time.perf_counter() - started) * 1000
    record["output_sha256"] = hashlib.sha256(record["output"].encode()).hexdigest()
    return record


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("prompts", type=Path, help="JSON array of strings")
    p.add_argument("output", type=Path, help="New output file; never overwritten")
    p.add_argument("--repeat", type=int, default=3)
    p.add_argument("--timeout", type=float, default=60)
    p.add_argument("--command", nargs=argparse.REMAINDER, required=True, help="Local executable and argv; last option")
    args = p.parse_args()
    if not args.command or not 1 <= args.repeat <= 100 or args.timeout <= 0:
        p.error("Command, repeat count (1–100), and positive timeout required")
    prompts = json.loads(args.prompts.read_text(encoding="utf-8"))
    if not isinstance(prompts, list) or not all(isinstance(x, str) for x in prompts):
        p.error("Prompts must be a JSON array of strings")
    with args.output.open("x", encoding="utf-8") as f:
        for i, prompt in enumerate(prompts):
            for trial in range(args.repeat):
                row = execute(prompt, args.command, args.timeout)
                row.update(case_id=str(i), trial=trial + 1)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()


if __name__ == "__main__":
    main()
