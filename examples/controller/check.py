"""Check a single event record and bind the observed result to its bytes."""
import hashlib
import json
from pathlib import Path
import sys

path = Path(sys.argv[1])
data = path.read_bytes()
record = json.loads(data)
expected = int(sys.argv[2])
passed = record.get("id") == "P01" and record.get("seats") == expected
print(json.dumps({"file": path.name, "sha256": hashlib.sha256(data).hexdigest(),
                  "expected_seats": expected, "actual_seats": record.get("seats"),
                  "passed": passed}, indent=2))
sys.exit(0 if passed else 1)
