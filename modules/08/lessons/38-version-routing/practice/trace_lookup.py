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


