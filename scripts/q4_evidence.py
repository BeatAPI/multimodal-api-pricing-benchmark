"""Offline Q4 price reconciliation and generation ledgers (USD)."""
import csv
import hashlib
import json
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes(), parse_float=D)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def catalogue(evidence, quotes, fmt):
    snapshots = []
    for suffix, digest in [('25', 'checked_dec25_sha256'), ('25_late', 'checked_dec25_late_sha256'),
                           ('26', 'snapshot_sha256')]:
        path = DATA / f'catalogue_2026_12_{suffix}.json'
        assert sha(path) == evidence[digest], path
        raw = read(path)['data']
        assert raw['checkedAt'] == '2026-12-' + suffix[:2] and raw['currency'] == 'USD'
        snapshots.append(raw['groups'])
    old, late, current = snapshots
    assert late == current
    assert evidence['checkedAt'] == evidence['checked'] == '2026-12-26'
    assert datetime.fromisoformat(evidence['retrieved_utc']) == datetime.fromisoformat(evidence['retrieved_bjt'])
    before, after = [{g['model']: g for g in groups} for groups in (old, current)]
    assert len(before) == len(old) == 146 and len(after) == len(current) == 147
    assert after.keys() - before.keys() == {'gemini-3.8-flash-tts'}
    assert not before.keys() - after.keys()
    assert not any('minimax h4' in name.lower() for name in after)
    # Compare every field, including token rates and surcharge schedules.
    # Two time-of-day flags switched off without changing their pricing rules.
    omni = 'Gemini Omni 1.2 Flash'
    for name, previous in before.items():
        now = after[name]
        if name in ('deepseek-v4-pro-0813-hc', 'deepseek-v4.1-flash-hc'):
            rule, = previous['timeRules']
            assert rule['active'] is True
            previous = dict(previous, timeRules=[dict(rule, active=False)])
        if name == omni:
            previous = dict(previous, specs=[
                dict(s, beatapiUsd=s['beatapiUsd'] * 3 / 7) for s in previous['specs']])
        assert previous == now, name
    live = {s['id']: s for g in current for s in g['specs']}
    assert len(live) == sum(len(g['specs']) for g in current) == 628
    assert sum(len(g['specs']) for g in old) == 626
    assert sum(len(g.get('tokenRates', [])) for g in current) == 36
    assert len(after['gemini-3.8-flash-tts']['specs']) == 2
    indexed = {s['id']: s for s in before[omni]['specs']}
    matched = {s['id']: s for s in evidence['specs']}
    assert len(matched) == len(evidence['specs']) == 83
    for sku, spec in matched.items():
        assert D(str(spec['usd'])) == live[sku]['beatapiUsd'] and spec['spec'] == live[sku]['spec'], sku
    public = [r for r in quotes if r['provider'] == 'BeatAPI']
    assert len(public) == 84 and {r['snapshot_id'] for r in public} == matched.keys()
    comparison = {}
    for row in public:
        sku = row['snapshot_id']
        assert row['checked'] == evidence['checkedAt'] and row['model'] == matched[sku]['model']
        if row['model'] == omni:
            assert D(row['index_usd']) == indexed[sku]['beatapiUsd']
            tier = row['resolution']
            comparison['old_' + tier] = fmt(row['index_usd'], 6)
            comparison['rate_' + tier] = fmt(row['source_rate'], 4)
            comparison['omni_cut'] = fmt(100 * (1 - D(row['usd_per_output']) / D(row['index_usd'])), 2)
    return dict(**comparison, groups_old=str(len(old)), groups_now=str(len(current)), catalogue_now=str(len(live)),
                catalogue_old=str(sum(len(g['specs']) for g in old)),
                token_rates=str(sum(len(g.get('tokenRates', [])) for g in current)))


def check_originals(base, manifest, published, prices):
    """Optional check against the author's private archive. Never print task identifiers."""
    a = base / '2026-12-25_One_Photo_Ten_Video_Ads/v3/guide'
    b = base / '2026-12-25_Reusable_AI_UGC_Spokesperson/v2'
    for filename, digest in manifest['source_sha256'].items():
        assert sha(base / filename) == digest, filename
    receipts, ledger = read(a / 'settled.json'), rows(a / 'ledger.csv')
    excerpt = read(a / 'pricing-excerpt.json')
    assert len(receipts) == 21 and len(ledger) == 10
    assert excerpt['checkedAt'] == '2026-12-25'
    for group in excerpt['groups']:
        for spec in group['specs']:
            assert spec['beatapiUsd'] == prices[spec['id']]
    for i, receipt in enumerate(receipts):
        entry = published[i]
        usage, req = receipt['usage'], receipt['request']
        assert receipt['status'] == 'succeeded' and usage['credits_refunded'] == 0
        assert usage['credits_settled'] == usage['credits_charged'] == D(entry['usd'])
        video = i > 0 and i % 2 == 0
        assert req['resolution'] == ('720p' if video else '1K')
        assert receipt['model'] == ('muse-video-2' if video else 'nano-banana-3')
        if video:
            assert req['duration'] == usage['billable_duration_seconds'] == 8 and req['generate_audio']
        if i:
            line = ledger[(i - 1) // 2]
            assert line['shot'].zfill(2) == entry['item'] and line['scene'] == entry['scene']
            assert receipt['id_suffix'] == line['video_suffix' if video else 'still_suffix']
            assert D(entry['usd']) == D(line['video_USD' if video else 'frame_USD'])
            subtotal = D(line['video_USD']) + D(line['frame_USD'])
            assert D(line['allocated_incl_pack_USD']) == subtotal + D(published[0]['usd']) / 10
            parent = receipts[i - 1 if video else 0]
            assert parent['url_sha256'] in str(req['reference_images' if video else 'images'][0])
    priced = [r for r in rows(b / '费用.csv') if r['美元报价估算'] != '未报价']
    assert len(priced) == 6
    for row, entry in zip(priced, published[21:]):
        assert row['实扣'] == '未返回' and row['数量'] == '1'
        assert row['用途'] == entry['item'] and row['计价项'] == entry['sku']
        assert D(row['美元报价估算']) == D(entry['usd'])


def batches(prices, fmt, archive_root=None):
    path = DATA / 'batch_costs.csv'
    manifest, entries = read(DATA / 'batch_provenance.json'), rows(path)
    assert sha(path) == manifest['extract_sha256']
    assert len(entries) == 27 and manifest['currency'] == 'USD'
    if archive_root:
        check_originals(archive_root, manifest, entries, prices)
    a, b = entries[:21], entries[21:]
    assert all(r['case'] == 'A' and r['basis'] == 'settled' and D(r['refund_usd']) == 0 for r in a)
    assert all(r['case'] == 'B' and r['basis'] == 'list_estimate' and not r['refund_usd'] for r in b)
    assert all(D(r['usd']) == prices[r['sku']] for r in b)
    frames, videos = a[1::2], a[2::2]
    assert all(f['role'] == 'frame' and f['item'] == v['item'] and v['role'] == 'video'
               and D(v['usd']) == prices[v['sku']] for f, v in zip(frames, videos))
    assert {r['item']: r['review'] for r in videos if r['review'] != 'retained'} == {
        '03': 'cropped_rim', '06': 'extra_impacts'}
    pack = D(a[0]['usd'])
    still = sum(D(r['usd']) for r in frames)
    clips = sum(D(r['usd']) for r in videos)
    n = len(videos)
    kept = sum(r['review'] == 'retained' for r in videos)
    total = pack + still + clips
    unit = (still + clips) / n
    assert [r['item'] for r in b] == ['ref', 'en', 'ko', 'ja', 'ru', 'ru2']
    ref, take = D(b[0]['usd']), D(b[1]['usd'])
    assert all(r['role'] == 'video' and D(r['usd']) == take for r in b[1:])
    languages = len(b) - 2
    initial = ref + languages * take
    final = initial + take
    values = dict(a_pack=fmt(pack, 6), a_frames=fmt(still, 6), a_video=fmt(clips, 6),
                  a_reuse=fmt(total - pack, 6), a_total=fmt(total, 6), a_mean=fmt(total / n),
                  a_kept=str(kept), a_n=str(n), a_unit=fmt(total / kept),
                  a_reject=fmt(100 * D(n - kept) / n, 0), a_premium=fmt(100 * D(n - kept) / kept, 0),
                  a_variable=fmt(unit, 7), b_ref=fmt(ref, 6), b_take=fmt(take, 6),
                  b_reuse=fmt(initial - ref, 6), b_first=fmt(initial, 6), b_total=fmt(final, 6),
                  b_mean=fmt(initial / languages, 6), b_unit=fmt(final / languages),
                  b_exact=fmt(final / languages, 6), b_video_pct=fmt(100 * take / (initial - ref), 0),
                  b_all_pct=fmt(100 * take / initial, 2))
    for pct in (0, 10, 20, 30, 40, 50):
        k = 100 - pct
        spend = pack + 100 * unit
        target = pack + 100 * unit / (1 - D(pct) / 100)
        values.update({f'scale_{pct}_kept': str(k), f'scale_{pct}_unit': fmt(spend / k),
                       f'scale_{pct}_total': fmt(target, 4),
                       f'scale_{pct}_attempts': fmt(D(10000) / k, 2)})
    values['scale_spend'] = fmt(spend, 6)
    return values
