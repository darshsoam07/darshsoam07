#!/usr/bin/env python3
"""Refresh the 'Recent work' table in README.md from the public GitHub API.

Stdlib only. Never fabricates: if a repo can't be read, its existing row is kept.
Exits 0 on API errors or rate limits so the workflow never commits a broken table.
"""
import json, os, re, sys, urllib.request, urllib.error

OWNER = 'darshsoam07'
REPOS = [('FailureLab', 'FailureLab'), ('ShopPilot', 'ShopPilot'),
         ('QueryVault', 'QueryVault-Project'), ('LedgerOps', 'Expense-Tracker-with-Insights')]
START, END = '<!-- recent-work:start -->', '<!-- recent-work:end -->'

def api(path):
    req = urllib.request.Request(f'https://api.github.com{path}', headers={
        'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-readme-updater'})
    tok = os.environ.get('GITHUB_TOKEN')
    if tok: req.add_header('Authorization', f'Bearer {tok}')
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def latest(repo):
    for c in api(f'/repos/{OWNER}/{repo}/commits?author={OWNER}&per_page=15'):
        if len(c.get('parents', [])) == 1:  # skip merge commits
            msg = c['commit']['message'].splitlines()[0].replace('|', '\\|')
            return msg[:110], c['sha'][:7], c['commit']['author']['date'][:10]
    return None

def main():
    text = open('README.md', encoding='utf-8').read()
    m = re.search(re.escape(START) + r'\n(.*?)\n' + re.escape(END), text, re.S)
    if not m: sys.exit('markers not found')
    old = {re.search(r'\[(.+?)\]', l).group(1): l for l in m.group(1).splitlines()[2:]}
    rows = []
    for name, repo in REPOS:
        try: res = latest(repo)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            print(f'skip {repo}: {e}'); res = None
        if res:
            msg, sha, date = res
            rows.append(f'| [{name}](https://github.com/{OWNER}/{repo}) | [{msg}](https://github.com/{OWNER}/{repo}/commit/{sha}) | {date} |')
        elif name in old: rows.append(old[name])
    table = '| Project | Latest commit | Date |\n| --- | --- | --- |\n' + '\n'.join(rows)
    new = text[:m.start(1)] + table + text[m.end(1):]
    if new != text:
        open('README.md', 'w', encoding='utf-8').write(new); print('README updated')
    else: print('no change')

if __name__ == '__main__': main()
