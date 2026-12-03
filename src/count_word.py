import json
import re

FILES = ["../data/fixes_php.jsonl", "../data/fixes_python.jsonl"]


WORD = re.compile(r"[A-Za-z_$][A-Za-z0-9_]*") #$data = blabla gientai "$data" "bla bla"


#this word was seen in this repo
def memory(table, word, repo):
    if word not in table:
        table[word] = set()
    table[word].add(repo)


#words removed more often than added in one file
def count_words(path):
    removed_repos = {}  
    added_repos = {}    

    with open(path) as f:
        for text in f:
            record = json.loads(text)
            repo = record["repo_url"]
            for line in record["lines"]:
                for word in WORD.findall(line):
                    memory(removed_repos, word, repo)
            for line in record["fixed"]:
                for word in WORD.findall(line):
                    memory(added_repos, word, repo)

    results = []
    for word, repos in removed_repos.items():
        removed = len(repos)
        if removed < 5: #ignore words removed in fewer than 5 repos
            continue
        added = len(added_repos.get(word, set()))
        ratio = removed / (added + 1)
        results.append((ratio, removed, added, word))

    results.sort(reverse=True)

    print(f"===== {path} =====")
    print(f"{'ratio':>6} {'removed':>8} {'added':>6}  word")
    for ratio, removed, added, word in results[:40]:
        print(f"{ratio:6.2f} {removed:8} {added:6}  {word}")

    name = path.split("/")[-1].replace(".jsonl", "")
    with open(f"../results/_word_ranking_{name}.csv", "w") as out:
        out.write("ratio,removed,added,word\n")
        for ratio, removed, added, word in results:
            out.write(f"{ratio:.2f},{removed},{added},{word}\n")
    print()


for path in FILES:
    count_words(path)