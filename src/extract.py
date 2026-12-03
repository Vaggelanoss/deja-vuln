import json
import os
import psycopg2
from dotenv import load_dotenv


def split_diff(diff):
    removed = []  # - lines
    added = []    # + lines

    for line in diff.splitlines():
        if line.startswith("---") or line.startswith("+++"):  #no headers
            continue
        code = line[1:].strip()  #remove + - and spaces
        if line.startswith("-"):
            removed.append(code)
        elif line.startswith("+"):
            added.append(code)

    removed_set = set(removed)
    added_set = set(added)

    vuln = []
    for code in removed:
        if code in added_set:  #not really change
            continue
        if len(code) < 8:  #skip short lines like "}" 
            continue
        if code.startswith(("//", "#", "/*", "*")):  #comments
            continue
        vuln.append(code)

    fixed = []
    for code in added:
        if code in removed_set:  #not really change
            continue
        if len(code) < 8: #lines like eval($x) still remain 
            continue
        if code.startswith(("//", "#", "/*", "*")):
            continue
        fixed.append(code)

    return vuln, fixed


load_dotenv()

connection = psycopg2.connect(os.getenv("DB_CRED"))

query = """
SELECT string_agg(DISTINCT fix.cve_id, ', ') AS cves,
    fix.repo_url, changed.filename, changed.programming_language, changed.diff
FROM fixes fix
JOIN file_change changed ON changed.hash = fix.hash
WHERE changed.programming_language IN ('PHP', 'Python')
    AND fix.score >= 65
    AND changed.filename NOT ILIKE '%test%'
GROUP BY changed.file_change_id, fix.repo_url, changed.filename,
         changed.programming_language, changed.diff;
"""
saved_php = 0
saved_py = 0
skipped = 0

cursor = connection.cursor()
cursor.execute(query)

php_out = open("../data/fixes_php.jsonl", "w")
py_out = open("../data/fixes_python.jsonl", "w")
try:
    for row in cursor:
        cves, repo_url, filename, language, diff = row
        vuln, fixed = split_diff(diff)
        if len(vuln) == 0:
            skipped += 1
            continue
        record = {
            "cves": cves.split(", "),
            "repo_url": repo_url,
            "filename": filename,
            "lines": vuln,
            "fixed": fixed,
        }
        if language == "PHP":
            php_out.write(json.dumps(record) + "\n")
            saved_php += 1
        else:
            py_out.write(json.dumps(record) + "\n")
            saved_py += 1
finally:
    php_out.close()
    py_out.close()
    connection.close()

print(f"Saved PHP: {saved_php}")
print(f"Saved Python: {saved_py}")
print(f"Skipped (no vuln lines): {skipped}")