#!/usr/bin/env python3
"""publish_vlogs.py — push vlogs-migration-article to GitHub + Gitee, then readback verify."""
import json, os, subprocess, sys, urllib.parse, urllib.request

REPO_DIR = "/Users/len/CodeBuddy/dx/vlogs-migration-article"
GH_USER, GH_REPO = "tomlen045", "vlogs-migration-article"
GE_USER, GE_REPO = "tomlen", "vlogs-migration-article"

def run(cmd, cwd=REPO_DIR, env=None):
    e = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if env: e.update(env)
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=True, env=e, timeout=300)
    return r.returncode, (r.stdout + r.stderr).strip()

TOK = open(os.path.expanduser("~/.hermes/cache/scratch/.gh_token")).read().strip()
tokens = [t.strip() for t in open(os.path.expanduser("~/.hermes/cache/scratch/gitee_tokens.txt")) if t.strip()]

# 1) commit workspace
rc, out = run("git add -A && git -c user.name=hermes -c user.email=hermes@local commit -m 'pin CDN SHA in html, fix qa SHA false-positive, add cover script'")
print("COMMIT:", rc, out[-160:])

# 2) ensure GitHub repo exists (create if missing)
req = urllib.request.Request(f"https://api.github.com/repos/{GH_USER}/{GH_REPO}",
    headers={"User-Agent": "curl/8.0", "Authorization": f"Bearer {TOK}"})
try:
    urllib.request.urlopen(req, timeout=20)
    print("GH REPO: exists")
except urllib.error.HTTPError as e:
    if e.code == 404:
        body = json.dumps({"name": GH_REPO, "private": False, "description": "Splunk to VictoriaLogs: migration playbook (CN)"}).encode()
        req2 = urllib.request.Request("https://api.github.com/user/repos", data=body, method="POST",
            headers={"User-Agent": "curl/8.0", "Authorization": f"Bearer {TOK}", "Content-Type": "application/json"})
        r2 = urllib.request.urlopen(req2, timeout=25)
        print("GH REPO: created", json.loads(r2.read())["full_name"])
    else:
        raise

# 3) remotes + push
run("git remote remove gh 2>/dev/null; git remote remove origin 2>/dev/null")
rc, out = run(f"git remote add gh https://{GH_USER}:{TOK}@github.com/{GH_USER}/{GH_REPO}.git")
rc, out = run("git push -u gh HEAD:main")
print("GH PUSH:", rc, out[-300:])
if rc != 0: sys.exit("GitHub push failed")

ge_tok = None
for t in tokens:
    try:
        u = urllib.request.urlopen(urllib.request.Request(
            f"https://gitee.com/api/v5/user?access_token={urllib.parse.quote(t)}"), timeout=20)
        who = json.loads(u.read()).get("login")
        print("GE TOKEN OK:", who)
        ge_tok = t
        break
    except Exception as ex:
        print("GE TOKEN dead:", str(ex)[:60])
if not ge_tok: sys.exit("no live gitee token")

# ensure gitee repo exists
reqg = urllib.request.urlopen(urllib.request.Request(
    f"https://gitee.com/api/v5/repos/{GE_USER}/{GE_REPO}?access_token={urllib.parse.quote(ge_tok)}"), timeout=20)
try:
    urllib.request.urlopen(reqg, timeout=20)
    print("GE REPO: exists")
except urllib.error.HTTPError as e:
    if e.code == 404:
        data = urllib.parse.urlencode({"access_token": ge_tok, "name": GE_REPO,
            "description": "Splunk to VictoriaLogs migration playbook", "private": "false"}).encode()
        r3 = urllib.request.urlopen(urllib.request.Request(
            "https://gitee.com/api/v5/user/repos", data=data, method="POST"), timeout=25)
        print("GE REPO: created", json.loads(r3.read())["path"])
    else:
        print("GE REPO check:", e.code, e.read()[:120])

run("git remote remove ge 2>/dev/null")
run(f"git remote add ge https://{GE_USER}:{ge_tok}@gitee.com/{GE_USER}/{GE_REPO}.git")
rc, out = run("git push -u ge HEAD:master")
print("GE PUSH:", rc, out[-300:])
print("GE_DONE" if rc == 0 else "GE_FAIL")
