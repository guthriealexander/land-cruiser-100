"""Quantization for the real-time geometry, independent of Blender.

The animation code uses one isotropic scale for each movable part.
Prefer a nearby sampling grid that preserves thin faces. Omit triangles
with exactly zero area on that grid, before indexing and compression.
No vertex or face in the reference Blender model is changed here.
"""
import numpy as np

MAX = 32767


def _normal(pos, f):
    a, b, c = (pos[i] for i in f.T)
    return np.cross(b-a, c-a)


def _length(v):
    return np.sqrt(np.einsum("ij,ij->i", v, v))


def _risks(pos, f):
    # In grid units, rounding changes each edge by at most sqrt(3).
    # Bound the perturbation of the cross product. Larger faces keep
    # their orientation even on the coarsest candidate grid.
    a, b, c = (pos[i] for i in f.T)
    u, v = b-a, c-a
    n = np.cross(u, v)
    s = _length(n)
    suspect = s < 1.74 * (_length(u) + _length(v)) + 3.1
    return suspect, n[suspect], s[suspect]


def quantize(positions, triangles):
    """Return node translation, scale, signed 16-bit positions, live faces and loss metrics."""
    lo, hi = positions.min(axis=0), positions.max(axis=0)
    center = (lo + hi) * .5
    scale = max(float(np.max(hi-lo))*.5, 1e-4)
    assert np.isfinite(positions).all() and len(triangles)
    local = (positions-center)*(MAX/scale)
    risk, raw, twice = _risks(local, triangles)
    corners, ix = np.unique(triangles[risk].ravel(), return_inverse=True)
    small = local[corners]
    faces = ix.reshape(-1,3)
    mm2 = .5 * (scale*1000/MAX)**2

    def score(a, offset):
        # Use float64 for errors and int64 for exact quantized areas.
        cell = np.rint((small-offset)/a).astype(np.int64)
        n = _normal(cell, faces)
        absent = np.all(n == 0, axis=1)
        flip = np.einsum('ij,ij->i', raw, n) < 0
        lost = float(twice[absent].sum()) * mm2
        wrong = float(twice[flip].sum()) * mm2
        # Penalize enlargement of a tiny, reversed triangle as well.
        penalty = float(_length(n[flip].astype(float)).sum()) * (a*a*mm2)
        return (lost + wrong + penalty, int(absent.sum()+flip.sum()), lost, wrong)

    step = 1.
    offset = np.zeros(3)
    base = best = score(step, offset)
    if best[0] > .002:
        # Sub-cell translations and at most 0.06% extra span. Never
        # shrink the grid or silently clip a coordinate to an endpoint.
        for j in range(1,49 if best[0] > .05 else 17):
            a = 1 + (.5 + .38*j)/MAX
            b = ((np.array([.754877666, .569840291, .414213562])*j+.5)%1)-.5
            with_grid = score(a, b)
            if with_grid < best:
                step, offset, best = a, b, with_grid
                if best[0] < .0001:
                    break
    cells = np.rint((local-offset)/step)
    assert np.max(np.abs(cells)) <= MAX
    qp = cells.astype(np.int16)
    live = np.any(_normal(qp.astype(np.int64), triangles) != 0, axis=1)
    if not live.any():
        raise ValueError('No faces survived quantization')
    return center+offset*(scale/MAX), scale*step, qp, live, (base, best)
