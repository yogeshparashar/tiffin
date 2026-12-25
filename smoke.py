"""After a deploy to staging: is it up, is it the new version, can it take one order?
Run with: python smoke.py http://127.0.0.1:8000 dev"""
import json
import sys
from urllib.request import urlopen

url, expected = sys.argv[1], sys.argv[2]
with urlopen(url + "/healthz", timeout=10) as reply:
    running = json.load(reply)["version"]
if running != expected:
    sys.exit(f"expected version {expected}, but {running} is running")
with urlopen(url + "/api/orders", data=b'{"dish": "dal-rice", "boxes": 1}', timeout=10) as reply:
    print(f"version {running} is up and took order {json.load(reply)['id']}")
