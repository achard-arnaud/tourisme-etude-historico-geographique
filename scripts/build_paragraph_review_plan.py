#!/usr/bin/env python3
"""Build a review work plan without changing story status or source evidence."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from output_state import canonical_markdown_path
from side_story_contract import load_side_stories, _contains_anchor, _strip_markup
from build_drafting_packets import fragment_refs
from materialize_side_stories import validate_narrative_depth, _validate_takeaway


def build_review_plan(project: Path, packet_dir: Path) -> dict:
    project, packet_dir = Path(project), Path(packet_dir)
    canonical = canonical_markdown_path(project).read_text(encoding='utf-8')
    packets = {}
    for path in sorted(packet_dir.glob('*.json')):
        data = json.loads(path.read_text(encoding='utf-8'))
        if data.get('class') == 'drafting_arc_packet':
            packets.setdefault(str(data.get('arc')), []).append(data)
    items = []
    for _, story in load_side_stories(project):
        if story.get('status') != 'promoted' or not (story.get('render') or {}).get('required_in_reader'):
            continue
        sid = str(story.get('id', ''))
        anchor = str((story.get('placement') or {}).get('section_anchor') or '')
        lineage = story.get('lineage') or {}
        claim_ids = sorted(set(map(str, lineage.get('claim_ids') or [])))
        source_ids = sorted(set(map(str, lineage.get('source_ids') or [])))
        reasons = []
        candidates = packets.get(str(story.get('arc')), [])
        packet = {}
        if not candidates:
            reasons.append('packet_missing')
        elif len(candidates) != 1:
            reasons.append('packet_ambiguous')
        elif candidates[0].get('project') != project.resolve().name:
            reasons.append('packet_project_mismatch')
        else:
            packet = candidates[0]
        claims = {str(c['id']): c for c in packet.get('claims', []) if c.get('id')}
        known_fragments = {str(f['id']) for f in packet.get('fragments', []) if f.get('id')}
        known_sources = {str(src['id']) for src in packet.get('sources', []) if src.get('id')}
        refs = fragment_refs(story)
        for cid in set(claim_ids) & claims.keys():
            refs.update(fragment_refs(claims[cid]))
        fragment_ids = sorted(refs & known_fragments)
        missing_claims = sorted(set(claim_ids) - set(claims))
        if not sid: reasons.append('missing_story_id')
        if not _strip_markup(anchor) or not _contains_anchor(canonical, anchor):
            reasons.append('anchor_unresolved')
        if not claim_ids and not source_ids: reasons.append('evidence_lineage_missing')
        if missing_claims: reasons.append('claim_missing_from_packet')
        if refs - known_fragments: reasons.append('fragment_missing_from_packet')
        if set(source_ids) - known_sources: reasons.append('source_missing_from_packet')
        try:
            _validate_takeaway(story)
            if story.get('materialization_mode') != 'existing_fragment':
                # The canonical post-review placement path requires a written body.
                body = str((story.get('content') or {}).get('body_markdown') or '').strip()
                if not body:
                    reasons.append('body_missing')
                else:
                    validate_narrative_depth(story, body)
        except (RuntimeError, ValueError, KeyError) as error:
            reasons.append('narrative_not_ready: ' + str(error))
        items.append({'side_story_ids': [sid], 'arc': story.get('arc'), 'anchor': anchor,
                      'claim_control_ids': claim_ids, 'narrative_fragment_ids': fragment_ids,
                      'source_ids': source_ids, 'disposition': 'unresolved' if reasons else 'resolved',
                      'reasons': reasons, 'reviewed': False})
    return {'schema_version': 1, 'class': 'paragraph_review_plan', 'counts': {
        'required_promoted_side_stories': len(items),
        'resolved_required_side_stories': sum(i['disposition'] == 'resolved' for i in items)},
        'work_items': items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('packets', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    plan = build_review_plan(args.project, args.packets)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return int(any(item['disposition'] != 'resolved' for item in plan['work_items']))

if __name__ == '__main__':
    raise SystemExit(main())
