# deja-vuln

Find recurring vulnerable code patterns from the MoreFixes dataset (Stage 1),
then search GitHub for the same patterns in other projects (Stage 2).

## Setup

1. Install dependencies:
   ```bash
   pip install psycopg2-binary python-dotenv requests matplotlib numpy semgrep
   ```

2. Start the MoreFixes database (needs Docker):
   ```bash
   git clone https://github.com/JafarAkhondali/Morefixes
   cd Morefixes && docker compose up -d
   ```

3. Create a `.env` file in the project root:
   ```
   DB_CRED=postgresql://user:pass@localhost:5432/morefixes
   GITHUB_TOKEN=your_github_token
   ```

4. Create the output folders:
   ```bash
   mkdir -p data results
   ```

## Run

All scripts are run from inside the `src/` folder:
```bash
cd src
```

### Stage 1 — find patterns
1. `python extract.py`          # DB -> data/fixes_php.jsonl, fixes_python.jsonl
2. `python count_func.py`       # -> results/_func_ranking_*.csv
3. `python count_word.py`       # -> results/_word_ranking_*.csv
4. `python find_recurring.py`   # -> results/recurring_*.csv

### Stage 2 — search GitHub
1. `python git.py`              # 6 queries -> results/github_*.csv
2. `python filter.py`           # -> results/filtered.csv
3. `python counting_stars.py`   # -> results/ranked_repos.csv

## Manual check (optional)

## Manual check (optional)

Pick a repo from the top of `ranked_repos.csv`, clone it, and run Semgrep to
confirm user input reaches the sink. Example (reproduces CVE-2025-63951):
```bash
git clone --depth 1 https://github.com/MiczFlor/RPi-Jukebox-RFID
semgrep --config php_unserialize.yaml RPi-Jukebox-RFID/
```
Expected: one finding in `htdocs/rss-mp3.php`, `$_GET['rss']` into `unserialize`.
`py_deser.yaml` does the same for Python deserializers.

## Layout

```
src/        scripts and Semgrep rules
data/       extracted fix lines (gitignored)
results/    rankings, search results, figures
.env        DB credentials and GitHub token (gitignored)
```