#!/usr/bin/env python3
"""Sets 'Last Updated' on every page from git: today if the file has uncommitted changes, else its last commit date.
Run before each commit (the pre-commit hook does this automatically)."""
import re, subprocess, glob, os, datetime
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
today = datetime.date.today()
dirty = {l[3:].strip().strip('"') for l in subprocess.run(["git","status","--porcelain"],capture_output=True,text=True).stdout.splitlines()}
def last_commit(f):
    out = subprocess.run(["git","log","-1","--format=%cs","--",f],capture_output=True,text=True).stdout.strip()
    return datetime.date.fromisoformat(out) if out else today
changed = []
for f in sorted(glob.glob("*.html")):
    s = open(f).read()
    if "Last Updated" not in s: continue
    d = today if f in dirty else last_commit(f)
    def sub(m):
        old = m.group(2)
        new = f"{d.day} {d:%B %Y}" if re.match(r"\d{1,2} ", old) else f"{d:%B %Y}"
        return m.group(1) + new
    n = re.sub(r"(Last Updated:\s*)([A-Za-z0-9 ]+?\d{4})", sub, s)
    if n != s:
        open(f, "w").write(n); changed.append(f)
print("updated:", ", ".join(changed) or "none")
