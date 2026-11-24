# Project Proposal: Identifying Zero-Day Recurring Vulnerabilities in GitHub (Topic 8)

**Student:** Evangelos Lempesis (individual project)

## deja-vuln ?

The name comes from "déjà vu", the feeling of having seen something before.

## Goal

Vulnerable code often gets copied between projects, so a vulnerability fixed in one project can stay unpatched in others. Following the "Eradicating the Unseen" study, I will look for vulnerable code patterns that recur in the MoreFixes dataset and then search GitHub for other projects that still contain them.

## Dataset

MoreFixes, latest release, already set up locally as a PostgreSQL database with Docker. I will only use fixes with a score of at least 65, as the authors recommend.

## Scope

I will focus on PHP and Python, and extend to C if time allows.

## Method

1. Extract the vulnerable code (the code before each fix) for PHP and Python from the database.
2. Find vulnerable code that appears in more than one project. These are the candidate recurring vulnerabilities. I will pick a few of the best ones for each language.
3. Search GitHub for these patterns using the GitHub code search API.
4. Filter the results with Semgrep and check the most promising ones manually, by running them locally. The criteria for selecting the most promising results will be described in the report.
5. If the stars align and I find real vulnerabilities, report them to the maintainers(my first CVE??).
## Tools

Python, PostgreSQL, Docker, GitHub API, Semgrep.

## Deliverables

The code for finding patterns and for the GitHub search, a README on how to run it and a report with the patterns found and the search results.

## AI Disclosure

I use an AI assistant (Claude, by Anthropic) to help with grammar and wording in my written texts and with debugging my code. I make the decisions about the project, I do the analysis, and I check all results myself.