import json
import keyword
import re
import csv

NAMES = ["fixes_php", "fixes_python"]
RATIO = 1.5  #if a word removed 1.5 times more _> dangerous


WORD = re.compile(r"[A-Za-z_$][A-Za-z0-9_]*")
CALL = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*)\s*\(")

#normalization
STRING = re.compile(r"\"[^\"]*\"|'[^']*'")  #text in "..." or '...'
NUMBER = re.compile(r"\b\d+\b")              #a whole number
PHP_VAR = re.compile(r"\$[A-Za-z_][A-Za-z0-9_]*")
# py name that is not a call (not before a dot and not after a dot)
PY_NAME = re.compile(r"(?<![\w.])[A-Za-z_][A-Za-z0-9_]*\b(?!\s*[(.])")
SUPERGLOBALS = {"$_GET", "$_POST", "$_REQUEST", "$_COOKIE","$_SESSION", "$_SERVER", "$_FILES", "$GLOBALS"}


#all words and function calls of a line
def tokens(line):
    return set(WORD.findall(line)) | set(CALL.findall(line))


#read the dangerous words from both rankings of one language
def load_dangerous(name):
    dangerous = set()
    for kind in ["word", "func"]:
        with open(f"../results/_{kind}_ranking_{name}.csv") as f:
            next(f)  #skip the header
            for text in f:
                ratio, removed, added, word = text.strip().split(",")
                if float(ratio) >= RATIO:
                    dangerous.add(word)
    return dangerous


#only for php: keep $_GET because its user input
def php_var(match):
    name = match.group(0)
    if name in SUPERGLOBALS:
        return name
    return "$VAR"


#for py keep keywords like "return", every other name becomes VAR
def py_name(match):
    name = match.group(0)
    if keyword.iskeyword(name) or name in ("STR", "NUM"):
        return name
    return "VAR"


#"outfile = tempfile.mktemp()" -> "VAR = tempfile.mktemp()"
def normalize(line, name):
    if line.startswith(("import ", "from ")):  # keep imports as they are
        return line
    line = STRING.sub("STR", line)
    line = NUMBER.sub("NUM", line)
    if name == "fixes_php":
        return PHP_VAR.sub(php_var, line)
    return PY_NAME.sub(py_name, line)


#project name of a repo (forks and mirrors count as one project)
def project(repo_url):
    return repo_url.rstrip("/").split("/")[-2].lower()


#dangerous patterns removed in 2 or more projects
def find_recurring(name, dangerous):
    patterns = {}  # normalized line -> what we know about it

    with open(f"../data/{name}.jsonl") as f:
        for text in f:
            record = json.loads(text)
            for line in record["lines"]:
                if not tokens(line) & dangerous:  #no dangerous word
                    continue
                key = normalize(line, name)
                if key not in patterns:
                    patterns[key] = {"projects": set(), "repos": set(), "cves": set(), "example": line}
                patterns[key]["projects"].add(project(record["repo_url"]))
                patterns[key]["repos"].add(record["repo_url"])
                patterns[key]["cves"].update(record["cves"])

    recurring = []
    for key, info in patterns.items():
        if len(info["projects"]) >= 2:  #at least 2 different projects
            recurring.append((len(info["projects"]), key))
    recurring.sort(reverse=True)

    print(f"Dangerous patterns: {len(patterns)}")
    print(f"Found in 2+ projects: {len(recurring)}")
    print()
    for count, key in recurring[:30]:
        info = patterns[key]
        repos = sorted(info["repos"])
        print(f"{count:3} | {key}")
        print(f"      example: {info['example']}")
        print(f"      repos: {', '.join(repos[:3])}")
    print()



    with open(f"../results/recurring_{name}.csv", "w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["projects", "pattern", "example", "repos", "cves"])
        for count, key in recurring:
            info = patterns[key]
            writer.writerow([count, key, info["example"], " ".join(sorted(info["repos"]))," ".join(sorted(info["cves"]))])


for name in NAMES:
    dangerous = load_dangerous(name)
    print(f"===== {name} =====")
    print(f"Dangerous words: {len(dangerous)}")
    find_recurring(name, dangerous)