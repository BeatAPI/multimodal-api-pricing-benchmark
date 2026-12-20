"""Recompute public-rate comparisons and audit all marked paper values. Python 3.9+."""
import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[1]
KEY = ('model', 'resolution', 'output_seconds', 'reference_seconds', 'audio')


def fmt(value, places=4):
    return format(D(value).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP), 'f')


def compute():
    with (ROOT / 'data/pricing_snapshot_2026_12.csv').open() as f:
        rows = list(csv.DictReader(f))
    evidence = json.loads((ROOT / 'data/beatapi_matched_specs.json').read_text())
    prices = {s['id']: D(str(s['usd'])) for s in evidence['specs']}
    groups = defaultdict(list)
    for row in rows:
        assert row['source'].startswith('https://') and row['checked'], row
        assert abs(D(row['source_rate']) * D(row['billed_units']) -
                   D(row['usd_per_output'])) <= D('0.000001'), row
        if row['event_source_rate'] and row['event_usd_per_output']:
            assert abs(D(row['event_source_rate']) * D(row['billed_units']) -
                       D(row['event_usd_per_output'])) <= D('0.000001'), row
        if row['snapshot_id']:
            assert D(row['usd_per_output']) == prices[row['snapshot_id']], row
        groups[tuple(row[k] for k in KEY)].append(row)
    values = {
        'records': str(len(rows)),
        'vendors': str(len({r['provider'] for r in rows})),
        'models': str(len({r['model'] for r in rows})),
        'specs': str(len(groups)),
        'matched': str(len(prices)),
        'changed': str(sum(D(r['index_usd']) != D(r['usd_per_output']) for r in rows)),
        'multi': str(sum(len(rs) > 1 for rs in groups.values())),
    }
    spreads = []
    for key, records in sorted(groups.items()):
        assert len({r['provider'] for r in records}) == len(records), key
        ps = sorted(D(r['usd_per_output']) for r in records)
        tag = '|'.join(key)
        fields = {
            'n': str(len(ps)),
            'min': fmt(ps[0], 6),
            'median': fmt(median(ps), 6),
            'max': fmt(ps[-1], 6),
            'spread': fmt(ps[-1] / ps[0], 2) if len(ps) > 1 else 'N/A',
        }
        values.update({tag + ':' + name: value for name, value in fields.items()})
        spreads.append([*key, *fields.values()])
        for row in records:
            values[tag + ':' + row['provider']] = fmt(row['usd_per_output'], 6)
    p = D(values['Seedance 2.5|720p|8|0|model default:median'])
    draft = prices['seedance-2.5-flash-480p']
    scenarios = []
    for t in (0, 5, 10, 15):
        for a in (D(0), D('.5'), D(1)):
            for c in (0, 10, 25):
                tfrac, cfrac = D(t) / 100, D(c) / 100
                multiplier = (1 + a * tfrac + cfrac) / (1 - tfrac)
                tag = f'budget:{t}:{a}:{c}'
                values[tag] = fmt(500 * p * multiplier, 2)
                scenarios.append([t, str(a), c, fmt(multiplier, 6), values[tag]])
    values.update(
        base=fmt(p, 6),
        draft=fmt(draft, 6),
        direct=fmt(550 * p, 2),
        selective=fmt(500 * p + 50 * draft, 2),
        all_draft=fmt(500 * p + 550 * draft, 2),
        avoided=fmt(50 * (p - draft), 2),
        threshold=fmt(draft / (p - draft) * 100, 2),
    )
    return values, spreads, scenarios


class PaperNumbers(HTMLParser):
    def __init__(self):
        super().__init__()
        self.key = None
        self.values = []

    def handle_starttag(self, tag, attrs):
        key = dict(attrs).get('data-audit')
        if key:
            assert self.key is None
            self.key = key

    def handle_data(self, data):
        if self.key:
            self.values.append((self.key, data.strip()))

    def handle_endtag(self, tag):
        if tag in ('span', 'text'):
            self.key = None


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--verify', action='store_true')
    opt = args.parse_args()
    values, groups, scenarios = compute()
    print('Model | resolution | output s | reference s | audio | n | min | median | max | max/min')
    for row in groups:
        print(' | '.join(row))
    print('Technical % | failure coefficient | creative % | multiplier | 500-output USD')
    for row in scenarios:
        print(' | '.join(map(str, row)))
    print('Derived statistics and individual quoted rates')
    print(json.dumps(values, indent=2, sort_keys=True))
    if opt.verify:
        parser = PaperNumbers()
        parser.feed((ROOT / 'paper/src/paper.html').read_text())
        for key, display in parser.values:
            assert values[key] == display, (key, display, values[key])
        used = {k for k, v in parser.values}
        required_core = {
            'records', 'models', 'vendors', 'specs', 'multi', 'matched', 'changed',
            'base', 'draft', 'direct', 'all_draft', 'threshold',
            'Muse Video 2|720p|8|0|model default:spread',
            'Muse Video 2|720p|8|8|model default:spread',
            'Muse Image 2|default||0|model default:spread',
            'Seedance 2.6|720p|8|0|model default:spread',
            'Seedance 2.6|720p|8|8|model default:spread',
            'Seedance 2.6 Flash|720p|8|0|model default:spread',
            'PixVerse V7|720p|8|0|model default:spread',
            'Midjourney V9|Standard (4 images)||0|model default:BeatAPI',
            'Midjourney V9|4K (1 image)||0|model default:BeatAPI',
        }
        missing = required_core - used
        assert not missing, f'missing required audit claims: {missing}'
        assert sum(k.startswith('budget:') for k in used) == 36
        assert len(scenarios) == 36
        assert len(priced := {r[0] for r in groups}) == int(values['models'])
        assert priced and len(groups) == int(values['specs'])
        assert len(parser.values) >= 180, f'expected >=180 printed numeric claims, got {len(parser.values)}'
        print(f'PASS: {len(parser.values)} printed data values, {len(groups)} strata and 36 parameter combinations.')
