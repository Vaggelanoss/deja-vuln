import csv
import glob
from collections import defaultdict

#path/repo words that mean not a real target
NOISE = [
    "test", "fixture", "benchmark", "bench", "example", "demo", "sample",
    "corpus", "vuln", "exploit", "exploitdb", "ctf", "poc", "payload",
    "tainted", "scanner", "sast", "semgrep", "opengrep", "codeql", "snyk",
    "detector", "security-guidance", "security_scanner", "tutorial",
    "course", "study", "dataset", "generated", "evals", "fuzz", "badcode",
    "insecure", "malicious", "redteam", "red-team", "pentest", "writeup",
    "playground", "site-packages", "dist-packages", "node_modules", "venv",
    "rospkg", "skills/", "plugins/", "webshell", "malware", "backdoor", "shell", "c99", "c100", "wso",
    "alfa", "r57", "b374k", "labs", "lab", "dvwa", "oscp", "htb",
    "hackthebox", "vulnhub", "challenge", "piscine", "learning",
    "university", "homework", "exercise", "cheat", "termux", "kali",
    "malwares", "webshells",
]


def is_noise(repo, path, repos_per_path):
    text = (repo + "/" + path).lower()
    for word in NOISE:
        if word in text:
            return True
    #same exact path in many repos = copied/vendored file
    if len(repos_per_path[path]) >= 4:
        return True
    return False


#merge all github_*.csv, drop duplicate (repo, path)
rows = []
seen = set()
for f in glob.glob("../results/github_*.csv"):
    with open(f) as fh:
        reader = csv.reader(fh)
        next(fh)  #skip the header
        for repo, path, url in reader:
            key = (repo, path)
            if key not in seen:
                seen.add(key)
                rows.append((repo, path, url))

print("unique (repo, path):", len(rows))

#count in how many repos each path appears to catch copies
repos_per_path = defaultdict(set)
for repo, path, url in rows:
    repos_per_path[path].add(repo)

kept = [(r, p, u) for (r, p, u) in rows if not is_noise(r, p, repos_per_path)]
print("after filtering:", len(kept))

repos = sorted(set(r for r, p, u in kept))
print("unique repos surviving:", len(repos))

with open("../results/filtered.csv", "w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["repo", "path", "url"])
    for r, p, u in kept:
        writer.writerow([r, p, u])