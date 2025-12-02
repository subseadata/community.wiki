#!/usr/bin/env python3
"""Check all HTTP links in markdown files."""

import re
import requests
from pathlib import Path

# Find all links in all .md files
links = {}  # url -> [(file, line_num)]
for md_file in Path('.').glob('*.md'):
    for line_num, line in enumerate(open(md_file), 1):
        # Find [text](url) style links
        for match in re.finditer(r'\[([^\]]+)\]\(([^\)]+)\)', line):
            url = match.group(2)
            if url.startswith('http'):
                links.setdefault(url, []).append((md_file.name, line_num))

print(f"Checking {len(links)} unique URLs...\n")

# Headers to mimic a real browser
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

# Check each unique URL
broken = []
for url in links:
    try:
        # Try GET with a fresh session for each request (some sites don't like connection reuse)
        session = requests.Session()
        r = session.get(url, timeout=15, allow_redirects=True, headers=headers, verify=True)

        if r.status_code >= 400:
            broken.append((url, f"HTTP {r.status_code}"))
    except Exception as e:
        broken.append((url, str(e)))

# Report results
if broken:
    print(f"Found {len(broken)} broken links:\n")
    for url, error in broken:
        print(f"❌ {url}")
        print(f"   Error: {error}")
        for file, line in links[url]:
            print(f"   {file}:{line}")
        print()
else:
    print("✅ All links working!")
