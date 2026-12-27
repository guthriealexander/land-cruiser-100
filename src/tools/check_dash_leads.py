"""Sample clearances between separate dash, console and GPS harnesses.

After sync_wires.py, run python src/tools/check_dash_leads.py (requires NumPy).
Read-only. A pass means no sampled overlap between different groups listed
below. It does not check plugs, the body, insulation tails, movement, or
overlap within a harness. Shared breakouts have a 20 mm allowance. Use
check_harness.py for a separate geometry check.
"""
import itertools
import json
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parents[1]
HARNESSES = (
    'Dash wire', 'Instrument panel integration wire',
    'Instrument panel wire, to C28', 'Instrument panel No.3 wire',
    'GPS antenna cable', 'Column wire', 'Rear console box wire',
    'Lamp wire', 'Floor No.2 wire',
)
PITCH = 2.0
BREAKOUT = 20.0


def samples(path):
    points = np.asarray(path, dtype=float)
    if len(points) < 2 or not np.isfinite(points).all():
        raise ValueError('Invalid centerline')
    spans = []
    for a, b in zip(points, points[1:]):
        count = max(1, int(np.ceil(np.linalg.norm(a - b) / PITCH)))
        spans.append(np.linspace(a, b, count, endpoint=False))
    return np.vstack([*spans, points[-1]])


def collect():
    centers = json.loads((SRC / 'lc_wiring_lines.json').read_text('utf8'))
    rows = json.loads((SRC / 'page/wir_lines.json').read_text('utf8'))['seg']
    radii = {a + '>' + b: r for a, b, r, _ in rows}
    if len(radii) != len(rows):
        raise ValueError('Duplicate route. Check the direction and radius.')
    segments = []
    for name, path in centers.items():
        group, key = name.split('#')
        if group not in HARNESSES:
            continue
        r = radii[key]
        if not np.isfinite(r) or r <= 0:
            raise ValueError(name + ' has an invalid radius')
        points = samples(path)
        segments.append((group, key, points, r, points.min(0) - r, points.max(0) + r))
    missing = set(HARNESSES) - {s[0] for s in segments}
    if missing:
        raise ValueError('Missing harnesses. Run sync_wires.py and review ' + str(sorted(missing)))
    return segments


def contacts(segments):
    for first, second in itertools.combinations(segments, 2):
        group, a, p, r, low, high = first
        other, b, q, s, lo, hi = second
        if group == other or (high < lo).any() or (hi < low).any():
            continue
        for node in set(a.split('>')) & set(b.split('>')):
            origin = first[2][0 if a.split('>')[0] == node else -1]
            p = p[np.linalg.norm(p - origin, axis=1) >= BREAKOUT]
            q = q[np.linalg.norm(q - origin, axis=1) >= BREAKOUT]
        if not len(p) or not len(q):
            continue
        # Restrict to the common swept bounding box before the distance table.
        p = p[((p >= lo - r) & (p <= hi + r)).all(1)]
        q = q[((q >= low - s) & (q <= high + s)).all(1)]
        if not len(p) or not len(q):
            continue
        d2 = np.sum((p[:, None, :] - q[None, :, :]) ** 2, axis=-1)
        i, j = np.unravel_index(d2.argmin(), d2.shape)
        gap = np.sqrt(d2[i, j]) - r - s
        if gap < 0:
            yield f'{group} {a} at {p[i].round(1)} vs {other} {b} at {q[j].round(1)}, gap {gap:.2f} mm'


if __name__ == '__main__':
    segments = collect()
    issues = list(contacts(segments))
    print(', '.join(HARNESSES))
    print(f'{len(segments)} routes, spacing <= {PITCH:g} mm, '
          f'shared endpoint exclusion < {BREAKOUT:g} mm, {len(issues)} overlaps')
    for line in issues:
        print(line)
    if issues:
        raise SystemExit(1)
