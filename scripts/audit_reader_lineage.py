#!/usr/bin/env python3
"""Inventory reader sections and matching registered URLs; matching is not evidence review."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit, urlunsplit


def normalize(url):
    p = urlsplit(unquote(url))
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip('/'), p.query, ''))


def audit(markdown, sources):
    by_url = {normalize(s['url']): s for s in sources if s.get('url')}
    sections, current = [], None
    for line in markdown.splitlines():
        match = re.match(r'^(#{1,3})\s+(.+)$', line)
        if match:
            current = {'title': match.group(2), 'level': len(match.group(1)), 'registered_sources': [], 'unregistered_urls': []}
            sections.append(current)
        if current is None:
            continue
        for url in re.findall(r'\]\((https?://[^\s)]+)\)', line):
            record = by_url.get(normalize(url))
            if record:
                item = {'id': record['id'], 'tier': record.get('tier'), 'candidate_claims': record.get('claims_supported', [])}
                if item not in current['registered_sources']:
                    current['registered_sources'].append(item)
            elif url not in current['unregistered_urls']:
                current['unregistered_urls'].append(url)
    return {'sections': sections, 'limitations': 'URL matches identify possible sources, not verified support for any paragraph or claim; absence of a link is not evidence of inaccuracy.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--reader', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    reader = args.reader.read_bytes()
    source_path = args.project / '05_sources' / 'source_register.json'
    data = audit(reader.decode('utf-8'), json.loads(source_path.read_text(encoding='utf-8')))
    data['reader_sha256'] = hashlib.sha256(reader).hexdigest()
    data['source_register_sha256'] = hashlib.sha256(source_path.read_bytes()).hexdigest()
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Sections: {len(data['sections'])}; audit candidate only: {args.output}")

if __name__ == '__main__':
    main()
