import csv
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("GITHUB_TOKEN")

#sink and source: fewer results more likely exploitable
QUERIES = {
    "php_unserialize_get":     'unserialize($_GET language:php',
    "php_unserialize_post":    'unserialize($_POST language:php',
    "php_unserialize_cookie":  'unserialize($_COOKIE language:php',
    "py_pickle_loads_request": 'pickle.loads(request language:python',
    "py_yaml_load_request":    'yaml.load(request language:python',
    "py_os_system_request":    'os.system(request language:python',
}

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
}


#get up to 1000 results for one query 
def search(query):
    hits = []
    for page in range(1, 11):
        r = requests.get(
            "https://api.github.com/search/code",
            headers=HEADERS,
            params={"q": query, "per_page": 100, "page": page},
        )

        #403 = rate limited, wait and retry same page
        if r.status_code == 403:
            print("  rate limited, waiting 60s...")
            time.sleep(60)
            continue

        if r.status_code != 200:
            print(f"  error {r.status_code}: {r.json().get('message')}")
            break

        data = r.json()
        items = data.get("items", [])
        if not items:
            break  #no more results

        for item in items:
            hits.append({
                "repo": item["repository"]["full_name"],
                "path": item["path"],
                "url": item["html_url"],
            })

        total = data.get("total_count", 0)
        print(f"  page {page}: {len(items)} hits (total available: {total})")

        time.sleep(7)  #~10 req/min limit

    return hits


for name, query in QUERIES.items():
    print(f"===== {name} =====")
    print(f"query: {query}")
    hits = search(query)

    with open(f"../results/github_{name}.csv", "w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["repo", "path", "url"])
        for h in hits:
            writer.writerow([h["repo"], h["path"], h["url"]])

    print(f"saved {len(hits)} hits to github_{name}.csv")
    print()