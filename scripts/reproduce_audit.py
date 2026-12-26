"""Recompute public-rate comparisons, Veo 3.1 retry/ledger models, and audit all marked paper values. Python 3.9+."""
import argparse
import csv
import json
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from html.parser import HTMLParser
from pathlib import Path
from statistics import median
from q4_evidence import batches, catalogue

ROOT = Path(__file__).resolve().parents[1]
KEY = ('model', 'resolution', 'output_seconds', 'reference_seconds', 'audio')


def fmt(value, places=4):
    return format(D(value).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP), 'f')


def compute(archive_root=None):
    with (ROOT / 'data/pricing_snapshot_2026_12.csv').open() as f:
        rows = list(csv.DictReader(f))
    evidence = json.loads((ROOT / 'data/beatapi_matched_specs.json').read_text())
    prices = {s['id']: D(str(s['usd'])) for s in evidence['specs']}
    groups = defaultdict(list)
    for row in rows:
        assert row['source'].startswith('https://') and row['checked'], row
        units = D(row['billed_units'])
        assert D(row['source_rate']) * units == D(row['usd_per_output']), row
        if row['event_source_rate'] and row['event_usd_per_output']:
            assert D(row['event_source_rate']) * units == D(row['event_usd_per_output']), row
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
    values.update(catalogue(evidence, rows, fmt))
    values.update(batches(prices, fmt, archive_root))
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

    # Section 4.1: Vendor-neutral Seedance 2.5 720p sensitivity grid (continuity with v1.1-v1.3)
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

    # Section 4.2 (v1.4): Google Flow Subscription-Credit Wrappers vs. Metered Veo 3.1 API
    veo_lite_720_ba = D(values['Veo 3.1 Lite|720p|8|0|on:BeatAPI'])
    veo_lite_1080_ba = D(values['Veo 3.1 Lite|1080p|8|0|on:BeatAPI'])
    veo_fast_1080_ba = D(values['Veo 3.1 Fast|1080p|8|0|on:BeatAPI'])
    veo_lite_1080_vx = D(values['Veo 3.1 Lite|1080p|8|0|on:Google Vertex AI'])
    veo_fast_1080_vx = D(values['Veo 3.1 Fast|1080p|8|0|on:Google Vertex AI'])

    # Hook 1: Parametric failure/retry rate p in [0%, 50%] (no-refund alpha=1 vs 100% refund alpha=0)
    veo_retry_rows = []
    for pct in (0, 10, 20, 30, 40, 50):
        p_fail = D(pct) / 100
        mult = D(1) / (D(1) - p_fail)
        vx_fast_eff = veo_fast_1080_vx * mult
        vx_lite_eff = veo_lite_1080_vx * mult
        values[f'veo_p{pct}_mult'] = fmt(mult, 2)
        values[f'veo_p{pct}_vertex_fast'] = fmt(vx_fast_eff, 2)
        values[f'veo_p{pct}_vertex_lite'] = fmt(vx_lite_eff, 2)
        values[f'veo_p{pct}_beatapi_fast'] = fmt(veo_fast_1080_ba, 2)
        values[f'veo_p{pct}_beatapi_lite'] = fmt(veo_lite_1080_ba, 2)
        veo_retry_rows.append([
            f'{pct}%', fmt(mult, 2), fmt(vx_fast_eff, 2), fmt(vx_lite_eff, 2),
            fmt(veo_fast_1080_ba, 2), fmt(veo_lite_1080_ba, 2),
        ])
    vx_fast_p30 = veo_fast_1080_vx / D('0.70')
    vx_lite_p30 = veo_lite_1080_vx / D('0.70')
    values['veo_refund_mult'] = '1.00'
    values['veo_p30_fast_save_pct'] = fmt((vx_fast_p30 - veo_fast_1080_ba) / vx_fast_p30 * 100, 1)
    values['veo_p30_lite_save_pct'] = fmt((vx_lite_p30 - veo_lite_1080_ba) / vx_lite_p30 * 100, 1)

    # Hook 2: Pure Veo 3.1 10-clip 8s 1080p with audio comparison
    veo10_fast_ba = 10 * veo_fast_1080_ba
    veo10_fast_vx = 10 * veo_fast_1080_vx
    veo10_lite_ba = 10 * veo_lite_1080_ba
    veo10_lite_vx = 10 * veo_lite_1080_vx
    values.update(
        veo10_fast_beatapi=fmt(veo10_fast_ba, 2),
        veo10_fast_vertex=fmt(veo10_fast_vx, 2),
        veo10_fast_save_pct=fmt((veo10_fast_vx - veo10_fast_ba) / veo10_fast_vx * 100, 1),
        veo10_lite_beatapi=fmt(veo10_lite_ba, 2),
        veo10_lite_vertex=fmt(veo10_lite_vx, 2),
        veo10_lite_save_pct=fmt((veo10_lite_vx - veo10_lite_ba) / veo10_lite_vx * 100, 1),
    )

    # Hook 3: Two-stage Draft-to-Hero ledger (3x Lite 720p + 1x Fast 1080p vs 4x Vertex Fast 1080p)
    d2h_ba = 3 * veo_lite_720_ba + 1 * veo_fast_1080_ba
    d2h_vx = 4 * veo_fast_1080_vx
    values.update(
        d2h_beatapi=fmt(d2h_ba, 2),
        d2h_vertex=fmt(d2h_vx, 2),
        d2h_save_usd=fmt(d2h_vx - d2h_ba, 2),
        d2h_save_pct=fmt((d2h_vx - d2h_ba) / d2h_vx * 100, 1),
    )

    return values, spreads, scenarios, veo_retry_rows


class PaperNumbers(HTMLParser):
    def __init__(self):
        super().__init__()
        self.key = None
        self.values = []
        self.links = set()
        self.scale_bars = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            self.links.add(attrs.get('href'))
        if tag == 'rect' and attrs.get('x') == '58' and attrs.get('height') == '17':
            self.scale_bars.append(D(attrs['width']))
        key = attrs.get('data-audit')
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
    args.add_argument('--archive-root', type=Path, help='optional directory containing both original batches')
    opt = args.parse_args()
    if not __debug__:
        raise RuntimeError('Audit requires Python assertions. Disable optimization.')
    values, groups, scenarios, veo_retry_rows = compute(opt.archive_root)
    print('Model | resolution | output s | reference s | audio | n | min | median | max | max/min')
    for row in groups:
        print(' | '.join(row))
    print('Technical % | failure coefficient | creative % | multiplier | 500-output USD')
    for row in scenarios:
        print(' | '.join(map(str, row)))
    print('Veo 3.1 Parametric Retry Sensitivity (p | 1/(1-p) | Vertex Fast | Vertex Lite | BeatAPI Fast | BeatAPI Lite)')
    for row in veo_retry_rows:
        print(' | '.join(row))
    print('Derived statistics and individual quoted rates')
    print(json.dumps(values, indent=2, sort_keys=True))
    if opt.verify:
        parser = PaperNumbers()
        parser.feed((ROOT / 'paper/src/paper.html').read_text())
        assert parser.links == {'https://beatapi.io', 'https://beatapi.io/docs'}, parser.links
        assert parser.scale_bars == [D(fmt(D(values[f'scale_{pct}_total']) * 18, 2))
                                     for pct in range(0, 51, 10)]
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
            'Veo 3.1 Lite|720p|8|0|on:BeatAPI',
            'Veo 3.1 Lite|1080p|8|0|on:BeatAPI',
            'Veo 3.1 Lite|4K|8|0|on:BeatAPI',
            'Veo 3.1 Fast|720p|8|0|on:BeatAPI',
            'Veo 3.1 Fast|1080p|8|0|on:BeatAPI',
            'Veo 3.1 Fast|4K|8|0|on:BeatAPI',
            'Veo 3.1 Lite|1080p|8|0|on:Google Vertex AI',
            'Veo 3.1 Fast|1080p|8|0|on:Google Vertex AI',
            'veo_p30_mult', 'veo_refund_mult', 'veo_p30_vertex_fast', 'veo_p30_vertex_lite',
            'veo10_fast_beatapi', 'veo10_fast_vertex', 'veo10_fast_save_pct',
            'veo10_lite_beatapi', 'veo10_lite_vertex', 'veo10_lite_save_pct',
            'd2h_beatapi', 'd2h_vertex', 'd2h_save_pct',
        }
        required_core.update(k for k in values if k.startswith(('a_', 'b_', 'scale_', 'old_', 'rate_')))
        required_core.update(('groups_old','groups_now','catalogue_now','catalogue_old','omni_cut','token_rates'))
        missing = required_core - used
        assert not missing, f'missing required audit claims: {missing}'
        assert sum(k.startswith('budget:') for k in used) == 36
        assert len(scenarios) == 36
        assert len(priced := {r[0] for r in groups}) == int(values['models'])
        assert priced and len(groups) == int(values['specs'])
        assert len(parser.values) >= 396, f'expected >=396 printed numeric claims, got {len(parser.values)}'
        print(f"PASS: {len(parser.values)} printed values, {values['records']} quotes, {len(groups)} strata, "
              f"{values['matched']} matched SKUs, 36 budget cells, Veo retry and draft ledgers, "
              "3 catalogue snapshots, 27 batch entries, 6 scale scenarios, 0 mismatches.")
        if opt.archive_root:
            print('PASS: original source hashes, 21 settlements, 10 ledger pairs and 6 list estimates.')
