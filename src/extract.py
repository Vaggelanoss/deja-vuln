import json
import os
import psycopg2
from dotenv import load_dotenv


def vulnerable(diff):
    removed = [] # - lines
    added = set() # + lines

    for line in diff.splitlines():
        if line.startswith("---") or line.startswith("+++"): #no headers
            continue
        code = line[1:].strip() #remove + -
        if line.startswith("-"):
            removed.append(code)
        elif line.startswith("+"):
            added.add(code)

    result = []
    for code in removed:
        if code in added:
            continue
        if len(code) < 8: # short lines not sure about 8
            continue
        if code.startswith(("//", "#", "/*", "*")): #comments 
            continue
        result.append(code)
    return result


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
saved = 0
skipped = 0

cursor = connection.cursor()
cursor.execute(query)

out = open("../data/fixes.jsonl", "w")
try:
    for row in cursor:
        cves, repo_url, filename, language, diff = row
        lines = vulnerable(diff)
        if len(lines) == 0:
            skipped += 1
            continue
        record = {
            "cves": cves.split(", "),
            "repo_url": repo_url,
            "filename": filename,
            "language": language,
            "lines": lines,
        }
        out.write(json.dumps(record) + "\n")
        saved += 1
finally:
    out.close()
    connection.close()

print("Saved (with vuln lines) [", saved,"]")
print("Skipped (no vuln lines) [", skipped, "]")