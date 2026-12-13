MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 38: Version routing
Resource: trace_lookup.py
Purpose: Look up a saved response by request ID and check its recorded artifact identity.

from pathlib import Path
import json
import sys

response = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
for line in Path("requests.jsonl").read_text(encoding="utf-8").splitlines():
    record = json.loads(line)
    if record["request_id"] == response["request_id"]:
        for field in ("prediction", "artifact_version", "artifact_sha256"):
            if record[field] != response[field]:
                raise SystemExit("Response and request record disagree")
        print(json.dumps(record, indent=2))
        break
else:
    raise SystemExit("No matching request record")


Verified course plan date: 2026-11-04