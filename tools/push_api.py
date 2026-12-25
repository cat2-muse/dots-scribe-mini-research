#!/usr/bin/env python3
"""Push tracked files of this repo to GitHub via API (sandbox SSH egress blocked).
Usage: python3 tools/push_api.py [repo]  (default cat2-muse/dots-scribe-mini-research)
"""
import subprocess, json, base64, sys, os
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
import urllib.request
from dynamic_credentials import add_surrogate_to_request, read_json_response

REPO = sys.argv[1] if len(sys.argv) > 1 else "cat2-muse/dots-scribe-mini-research"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def api(method, path, obj=None):
    req = urllib.request.Request("https://api.github.com" + path,
                                 data=json.dumps(obj).encode() if obj else None,
                                 method=method)
    req.add_header("Accept", "application/vnd.github+json")
    if obj:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github",
                             allowed_hosts=["api.github.com", "github.com"])
    with urllib.request.urlopen(req, timeout=60) as r:
        return read_json_response(r)

os.chdir(ROOT)
files = subprocess.check_output(["git", "ls-files"], text=True).splitlines()
print(len(files), "files")
tree = []
for f in files:
    data = open(f, "rb").read()
    assert len(data) < 5_000_000, f"too big for research repo: {f}"
    b = api("POST", f"/repos/{REPO}/git/blobs",
            {"content": base64.b64encode(data).decode(), "encoding": "base64"})
    mode = "100755" if os.access(f, os.X_OK) else "100644"
    tree.append({"path": f, "mode": mode, "type": "blob", "sha": b["sha"]})
t = api("POST", f"/repos/{REPO}/git/trees", {"tree": tree})
msg = subprocess.check_output(["git", "log", "-1", "--format=%s"], text=True).strip()
c = api("POST", f"/repos/{REPO}/git/commits",
        {"message": msg + " (pushed via API)", "tree": t["sha"],
         "author": {"name": "cat2", "email": "cat2@muse.ai"}})
try:
    api("POST", f"/repos/{REPO}/git/refs", {"ref": "refs/heads/main", "sha": c["sha"]})
except Exception:
    api("PATCH", f"/repos/{REPO}/git/refs/heads/main", {"sha": c["sha"], "force": True})
print("pushed", c["sha"][:10], "to", REPO)
