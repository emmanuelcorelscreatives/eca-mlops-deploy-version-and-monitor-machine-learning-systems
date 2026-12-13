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
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError("invalid body size")
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict) or set(payload) != {"x"}:
                raise ValueError("expected only x")
            x = payload["x"]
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

port = int(sys.argv[2]) if len(sys.argv) > 2 else 0
with HTTPServer(("127.0.0.1", port), Handler) as server:
    print(json.dumps({"port": server.server_port}), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
