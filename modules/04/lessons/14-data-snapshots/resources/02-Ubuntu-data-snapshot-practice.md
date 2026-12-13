# Ubuntu data snapshot practice commands

## Setup and inputs

Use Ubuntu Bash with `python3` (standard library only) and the existing GNU
`mktemp`, `sha256sum`, `mkdir`, `cp`, and `cat` utilities. No virtual environment,
extra packages, training, services or network are needed. Run the blocks **in order
in one Bash terminal**, not via `sh`. `set -euo pipefail` stops on errors; an
expected rejection may close that shell when run as a script.
The commands create a fresh directory under your home directory. Keep the
printed directory path and run all later checks from that directory because
manifest paths are relative to it. The sample has a header and two rows.

## 1. Create the working input

A fresh directory avoids overwriting a previous exercise.

```bash
set -euo pipefail
practice_dir=$(mktemp -d "$HOME/data-snapshot.XXXXXX")
cd "$practice_dir"
printf '%s\n' 'age,income,label' '29,42000,0' '51,76000,1' > train.csv
pwd
```

## 2. Calculate source identity

Read the actual SHA256 digest; do not type a sample digest.

```bash
source_file=train.csv
hash=$(sha256sum -- "$source_file")
hash=${hash%% *}
printf '%s\n' "$hash"
```

## 3. Preserve a content-addressed copy

The hash-named directory is an identifier, not a storage lock. An existing directory must cause refusal, not overwrite.

```bash
mkdir -p snapshots
snapshot_dir="snapshots/$hash"
# mkdir without -p refuses an existing snapshot, including an interrupted one.
mkdir -- "$snapshot_dir"
snapshot_file="$snapshot_dir/train.csv"
cp -- "$source_file" "$snapshot_file"
```

## 4. Check the copied bytes

Only continue to the manifest after the saved copy matches the original digest. A source edit during the copy must not yield a completed record.

```bash
copy_hash=$(sha256sum -- "$snapshot_file")
copy_hash=${copy_hash%% *}
if [[ "$copy_hash" != "$hash" ]]; then
    printf '%s\n' 'Copy differs from source.' >&2
    exit 1
fi
```

## 5. Record the manifest

The five fields retain the original lesson contract. `bytes` is a JSON number from the actual file size, not a quoted string. Exclusive creation refuses an existing manifest.

```bash
manifest_path="$snapshot_dir/manifest.json"
python3 - "$hash" "$snapshot_file" "$manifest_path" <<'PYTHON'
import json
import sys
from pathlib import Path
hash_value, snapshot, manifest = sys.argv[1:]
record = {"source": "train.csv", "snapshot": snapshot, "algorithm": "SHA256",
          "sha256": hash_value, "bytes": Path(snapshot).stat().st_size}
with open(manifest, "x", encoding="utf-8") as stream:
    json.dump(record, stream, indent=2)
    stream.write("\n")
PYTHON
cat -- "$manifest_path"
```

## 6. Reopen and verify the saved record

Check the saved path against both the recorded SHA256 and numeric byte count, never against a new digest of the working file. A missing file also fails.

```bash
verify_snapshot() {
python3 - "$1" <<'PYTHON'
import hashlib
import json
import re
import sys
from pathlib import Path
try:
    record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    digest = record["sha256"]
    size = record["bytes"]
    if (record["algorithm"] != "SHA256" or record["source"] != "train.csv"
            or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            or type(size) is not int or size < 0
            or record["snapshot"] != f"snapshots/{digest}/train.csv"):
        raise ValueError("Invalid manifest fields (bytes must be a JSON integer).")
    saved = Path(record["snapshot"])
    actual = saved.read_bytes()
    if hashlib.sha256(actual).hexdigest() != digest or len(actual) != size:
        raise ValueError("Snapshot verification failed.")
except (OSError, ValueError, KeyError, TypeError) as error:
    print(f"Verification refused: {error}", file=sys.stderr)
    sys.exit(1)
print("Snapshot verified.")
PYTHON
}
verify_snapshot "$manifest_path"
```

## 7. Change only the working copy

Expected results in order: `False`, `True`, then `Snapshot verified.`. Do not edit the preserved copy or its manifest to make a check pass.

```bash
printf '%s\n' '34,51000,0' >> train.csv
working_hash=$(sha256sum -- train.csv)
working_hash=${working_hash%% *}
saved_hash=$(sha256sum -- "$snapshot_file")
saved_hash=${saved_hash%% *}
if [[ "$working_hash" == "$hash" ]]; then echo True; else echo False; fi
if [[ "$saved_hash" == "$hash" ]]; then echo True; else echo False; fi
verify_snapshot "$manifest_path"
```

## Exercise and expected results

1. Retrieve the manifest and saved file again: from the same practice directory,
   rerun `verify_snapshot "$manifest_path"`. Expect `Snapshot verified.` and exit 0.
2. Check no-overwrite without exiting the lesson shell:
   `if mkdir -- "$snapshot_dir"; then echo "Unexpected creation"; else echo "Existing snapshot refused"; fi`.
   Expect a directory-exists error and `Existing snapshot refused`; the saved
   bytes and manifest must remain unchanged. Do not delete that directory to retry.
3. In a **separate disposable copy** of the whole practice directory, change one
   byte of the saved CSV without changing its length. Reopen the original
   manifest there and run the verification function again. Expect
   `Verification refused: Snapshot verification failed.` and exit 1 even though
   the byte count still matches. Do not run the creation steps again.
4. In another disposable copy, change only the manifest's `bytes` number by one.
   Expect exit 1 despite a matching hash. A quoted size such as `"39"` must
   also be rejected: it is not a JSON integer. A removed saved CSV must fail,
   not fall back to the edited working file.

## Solution and interpretation

Use the stored record to check the preserved input, rather than recalculating
an identity from today's editable `train.csv`. Leave the baseline manifest and
snapshot untouched during negative exercises; use independent scratch copies.
A working-file edit does not redefine the selected input. For a changed training
input, select and record a new snapshot rather than overwrite the old one.
A same-length edit is detected by the hash; a false byte count is independently
rejected. The directory name itself enforces no immutability or approval.
Protect both the record and saved bytes from untracked replacement in a shared
workflow. A maliciously rewritten manifest is not authenticated by this check.
For multiple files, record and verify the complete file list and per-file hashes;
this exercise deliberately selects one CSV, not a directory-wide verifier.

The original PowerShell handout remains a passive Windows reference. This is
the primary Ubuntu route for the same source-data identity exercise, not a
Windows walkthrough. UTF-8 without a BOM and LF newlines here can yield a
different hash/size from the Windows-created file; verify actual bytes within
each route, never require cross-platform digest equality.
