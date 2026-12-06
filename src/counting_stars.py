import csv
import os
import requests
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"}

#unique repos from the filtered results
repos = set()
with open("../results/filtered.csv") as f:
    next(f)
    for row in csv.reader(f):
        repos.add(row[0])

print(f"fetching info for {len(repos)} repos...")

results = []
for i, repo in enumerate(sorted(repos)):
    r = requests.get(f"https://api.github.com/repos/{repo}", headers=HEADERS)
    if r.status_code != 200:
        continue  #repo deleted renamed private
    d = r.json()
    results.append({
        "repo": repo,
        "stars": d.get("stargazers_count", 0),
        "pushed": (d.get("pushed_at") or "")[:10],  #last activity date
        "archived": d.get("archived", False),
    })
    if i % 50 == 0:
        print(f"  {i}/{len(repos)}")

#most stars first
results.sort(key=lambda x: x["stars"], reverse=True)

with open("../results/ranked_repos.csv", "w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["stars", "pushed", "archived", "repo"])
    for x in results:
        writer.writerow([x["stars"], x["pushed"], x["archived"], x["repo"]])

print("\nTop 30:")
for x in results[:30]:
    print(f'{x["stars"]:6}  {x["pushed"]}  {"ARCH" if x["archived"] else "    "}  {x["repo"]}')