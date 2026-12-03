import json
import re

FILES = ["../data/fixes_php.jsonl", "../data/fixes_python.jsonl"]

# matches pickle.loads(
CALL = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*)\s*\(")


#this function was seen in this repo
def memory(table, func, repo):
    if func not in table:
        table[func] = set()
    table[func].add(repo)


def count_func(path):
    removed_repos = {}  #func -> repos where it was removed
    added_repos = {}    #func -> repos where it was added

    with open(path) as f:
        for text in f:
            record = json.loads(text)
            repo = record["repo_url"]
            for line in record["lines"]:
                for func in CALL.findall(line):
                    memory(removed_repos, func, repo)
            for line in record["fixed"]:
                for func in CALL.findall(line):
                    memory(added_repos, func, repo)

    results = []
    for func, repos in removed_repos.items():
        removed = len(repos)
        if removed < 5:  #ignore functions removed in fewer than 5 repos
            continue
        added = len(added_repos.get(func, set()))
        ratio = removed / (added + 1)
        results.append((ratio, removed, added, func))

    results.sort(reverse=True)

    print(f"===== {path} =====")
    print(f"{'ratio':>6} {'removed':>8} {'added':>6}  function")
    for ratio, removed, added, func in results[:40]:
        print(f"{ratio:6.2f} {removed:8} {added:6}  {func}")

    name = path.split("/")[-1].replace(".jsonl", "")

    with open(f"../results/_func_ranking_{name}.csv", "w") as out:
        out.write("ratio,removed,added,function\n")
        for ratio, removed, added, func in results:
            out.write(f"{ratio:.2f},{removed},{added},{func}\n")
    print()


for path in FILES:
    count_func(path)