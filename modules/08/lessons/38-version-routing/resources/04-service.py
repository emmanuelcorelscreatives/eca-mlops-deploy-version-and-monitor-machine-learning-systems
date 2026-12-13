MLOps: Deploy, Version and Monitor Machine-Learning Systems — Lesson 38: Version routing
Resource: service.py
Purpose: Local prediction service that selects an artifact at startup and records the artifact used for each prediction.

from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import hashlib
import json
import sys
import uuid

artifact_path = Path(sys.argv[1] if len(sys.argv) > 1 else "artifacts/model-v1.json")
raw = artifact_path.read_bytes()
model = json.loads(raw)
digest = hashlib.sha256(raw).hexdigest()
print(json.dumps({"loaded_path": str(artifact_path), "loaded_version": model["version"], "loaded_sha256": digest}), flush=True)

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/predict":
            self.send_error(404)
            return
        try:
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            x = json.loads(body)["x"]
            if type(x) is not int:
                raise ValueError("x must be an integer")
        except (ValueError, TypeError, KeyError):
            self.send_error(400)
            return

        response = {
            "prediction": model["weight"] * x + model["bias"],
            "request_id": uuid.uuid4().hex,
            "artifact_version": model["version"],
            "artifact_sha256": digest,
        }
        record = {**response, "artifact_path": str(artifact_path)}
        with open("requests.jsonl", "a", encoding="utf-8") as log:
            log.write(json.dumps(record) + "\n")
        print(json.dumps(record), flush=True)

        data = json.dumps(response).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()


Verified course plan date: 2026-11-04