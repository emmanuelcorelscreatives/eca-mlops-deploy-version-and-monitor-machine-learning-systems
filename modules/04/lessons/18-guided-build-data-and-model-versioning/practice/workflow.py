import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)


def digest(path):
    hasher = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def write_json(path, value):
    Path(path).write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def environment_record():
    return {
        "implementation": platform.python_implementation(),
        "python_version": sys.version,
        "dependencies": "Python standard library only",
    }


def baseline():
    if Path("manifest.json").exists():
        raise SystemExit("manifest.json exists; preserve this baseline")
    subprocess.run(
        [sys.executable, "train.py", "data/snapshot.csv", "artifacts/baseline.json"],
        check=True,
    )
    write_json("environment.json", environment_record())
    paths = {
        "data": "data/snapshot.csv",
        "lineage": "lineage.txt",
        "trainer": "train.py",
        "workflow": "workflow.py",
        "environment": "environment.json",
        "artifact": "artifacts/baseline.json",
    }
    files = {
        name: {"path": path, "sha256": digest(path)}
        for name, path in paths.items()
    }
    write_json("manifest.json", {
        "schema_version": 1,
        "files": files,
        "artifact_id": "sha256:" + files["artifact"]["sha256"],
        "build_command": [
            "python3", "train.py", "data/snapshot.csv", "artifacts/rebuilt.json"
        ],
        "expected": read_json("artifacts/baseline.json"),
        "comparison_policy": {
            "artifact_bytes_equal": True,
            "artifact_fields_equal": True,
            "accepted_artifact_difference": "none",
        },
    })
    print("Wrote manifest.json and artifacts/baseline.json")


def rebuild():
    manifest = read_json("manifest.json")
    for name, entry in manifest["files"].items():
        if digest(entry["path"]) != entry["sha256"]:
            raise SystemExit(f"recorded file changed: {name}: {entry['path']}")
    if read_json(manifest["files"]["environment"]["path"]) != environment_record():
        raise SystemExit("active Python environment differs from environment.json")
    command = manifest["build_command"]
    if command != [
        "python3", "train.py", "data/snapshot.csv", "artifacts/rebuilt.json"
    ]:
        raise SystemExit("unexpected build command")
    subprocess.run([sys.executable, *command[1:]], check=True)
    observed = read_json("artifacts/rebuilt.json")
    observed_digest = digest("artifacts/rebuilt.json")
    expected_digest = manifest["files"]["artifact"]["sha256"]
    fields_equal = observed == manifest["expected"]
    bytes_equal = observed_digest == expected_digest
    result = {
        "manifest": "manifest.json",
        "rebuild_artifact": "artifacts/rebuilt.json",
        "expected": manifest["expected"],
        "observed": observed,
        "expected_artifact_sha256": expected_digest,
        "observed_artifact_sha256": observed_digest,
        "artifact_fields_equal": fields_equal,
        "artifact_bytes_equal": bytes_equal,
        "status": "match" if fields_equal and bytes_equal else "needs_review",
        "difference_explanation": (
            "none" if fields_equal and bytes_equal
            else "Investigate and document differences before asserting equivalence."
        ),
    }
    write_json("verification.json", result)
    print("Wrote verification.json; status:", result["status"])
    if result["status"] != "match":
        raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"baseline", "rebuild"}:
        raise SystemExit("usage: python3 workflow.py baseline|rebuild")
    if sys.argv[1] == "baseline":
        baseline()
    else:
        rebuild()
