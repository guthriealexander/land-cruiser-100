"""Run in Blender on out/raw.blend or out/work.blend. No renders or saves.

Check the model's flange stations, support, access clearances and Cardan
geometry. Dimensions are in vehicle mm and are model regression checks,
not workshop specifications or measurements of a particular truck.
"""
import math
import sys
from functools import lru_cache
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lc_rig as rig
from lc_powertrain import ENGINE, TRANS, TRANSFER, FRONT_OUT, REAR_OUT

parts = {o['pid']: o for o in bpy.data.objects if o.type == 'MESH' and 'pid' in o}
X = np.array([1., 0., 0.])
front = 'Front propeller shaft'
rear = 'Rear propeller shaft'


def unit(v):
    return v / np.linalg.norm(v)


@lru_cache(None)
def geometry(name):
    obj = parts[name]
    mesh = obj.data
    xyz = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get('co', xyz.ravel())
    m = np.array(obj.matrix_world)
    xyz = (xyz @ m[:3, :3].T + m[:3, 3])[:, [1, 0, 2]] * 1000.
    mesh.calc_loop_triangles()
    tri = np.empty((len(mesh.loop_triangles), 3), np.int32)
    mesh.loop_triangles.foreach_get('vertices', tri.ravel())
    return xyz, tri


@lru_cache(None)
def surface(name):
    xyz, tri = geometry(name)
    return BVHTree.FromPolygons(xyz.tolist(), tri.tolist(), all_triangles=True)


def ring(name, c, axis, radius):
    # Verify a circle of vertices lies on the mating plane AND is concentric.
    vertices = geometry(name)[0] - c
    t = vertices @ axis
    r = np.linalg.norm(vertices - t[:, None] * axis, axis=1)
    count = np.sum((np.abs(t) < .08) & (np.abs(r - radius) < .08))
    assert count >= 12, (name, c, radius, count)


def installation():
    assert ENGINE == TRANS == TRANSFER, 'Bellhousing and HF2A joints must remain seated'
    ring('Automatic transmission (A750F)', [243.07 + TRANS, 0, 660], X, 206.5)
    ring('Automatic transmission (A750F)', [942.92 + TRANS, 0, 634], X, 122.)
    ring('Transfer case (HF2A)', [943. + TRANSFER, 0, 634], X, 122.)
    ring('Transfer front extension housing', [1018.78 + TRANSFER, -190., 542.], X, 82.)
    for side in (-1, 1):
        d = unit(np.array([0., -.4 * side, 1.]))
        for x in (877., 914.):
            p = np.array([x + TRANS, side * 60, 500])
            ring('Automatic transmission (A750F)', p + d * .07, d, 13.)
            ring('Transmission mount', p - d * 5.6, d, 11.8)
    fd = unit(np.array([210., 0., 54.]))
    a = np.array([250., -190., 480.]) + 37. * fd
    b = np.array([899. + FRONT_OUT, -190., 542.])
    c = np.array([1277. + REAR_OUT, -190., 542.])
    d = np.array([2607., -100., 382.])
    ring('Front differential drive pinion', a, fd, 45.)
    ring(front + ' flange yoke, front', a + .25 * fd, fd, 45.)
    ring(front + ' flange yoke, rear', b - .25 * X, X, 45.)
    ring('Transfer front output shaft', b, X, 48.)
    ring('Transfer rear output flange', c, X, 52.)
    ring(rear + ' flange yoke, front', c + .25 * X, X, 49.)
    ring(rear + ' flange yoke, rear', d - .25 * X, X, 49.)
    ring('Rear differential drive pinion', d + .08 * X, X, 48.)
    assert np.allclose(rig.HP['pt'], c + 46. * X)
    assert np.allclose(rig.HP['pd'], d - 46. * X)
    for name, mates in {
        'Automatic transmission (A750F)': ('Transfer case (HF2A)', 'Transmission mount',
                                             'Transmission inner wire'),
        'Transmission mount': ('Transmission crossmember', 'Transmission oil pan'),
        'Transmission shift control rod': ('Transmission refill plug', 'Front floor panel',
                                           'Transmission wire'),
        'Transfer shift lever rod': ('Transfer neutral position switch', 'Transfer L position switch'),
        'Transfer front extension housing': ('Transfer case (HF2A)',),
        'Transfer rear extension housing': ('Center differential case', 'Front seat track covers R'),
        'Transfer ground cable': ('Front seat track covers R',),
        'Transfer breather hose': ('Transmission breather tube', 'Front floor panel',
                                   'Dash panel (firewall)', 'Engine wire', 'Transfer wire',
                                   'Transmission wire'),
        'Transmission breather tube': ('Front floor panel',),
    }.items():
        for mate in mates:
            assert not surface(name).overlap(surface(mate)), (name, mate)
    print('Flange spans (mm)', np.linalg.norm(b-a), np.linalg.norm(d-c))
    return a + 46 * fd, b - 46 * X


def sweep(xyz, tri, p, q, fixtures):
    faces = tri.tolist()
    for angle in range(0, 360, 10):
        v = (xyz - p) @ rig.rot(q - p, math.radians(angle)).T + p
        tree = BVHTree.FromPolygons(v.tolist(), faces, all_triangles=True)
        for fixture in fixtures:
            assert not surface(fixture).overlap(tree), (angle, fixture)


def rear_motion():
    p, q = rig.HP['pt'], rig.HP['pd']
    u = unit(q - p)
    length = np.linalg.norm(q - p)
    xyz, tri = geometry(rear)
    spec = rig.rig_of(rear, '')
    t = (xyz - p) @ u
    radius = np.linalg.norm(xyz - p - t[:, None] * u, axis=1)
    # Only facets near No. 5 are required for the rotational clearance test.
    mask = (xyz[tri, 0].max(axis=1) > 1380) & (xyz[tri, 0].min(axis=1) < 1520)
    idx, faces = np.unique(tri[mask], return_inverse=True)
    for h in rig.STEP:
        pose = rig.poses(h)
        end = rig.ap(pose['A'], q)
        v = rig.moved(xyz, spec, pose)
        travel = np.linalg.norm(end - p) - length
        new_t = (v - p) @ unit(end - p)
        r = np.linalg.norm(v - p - new_t[:, None] * unit(end - p), axis=1)
        # The two ends must remain centred, and no facet may stretch
        # between the sliding male spline and the female yoke.
        assert np.allclose(r, radius)
        for joint, center, target in (('front', p, p), ('rear', q, end)):
            bone = rig.rig_of(rear + ' spider, ' + joint, '')['a']
            assert np.allclose(rig.ap(pose[bone], center), target)
        slide = new_t - t
        assert np.allclose(slide[t < 40], 0.) and np.allclose(slide[t > 175], travel)
        assert np.max(np.ptp(slide[tri], axis=1)) < 1.e-5
        assert 68 + travel > 54 and 186 + travel > 167, (h, travel)
        sweep(v[idx], faces.reshape(-1, 3), p, end, ('Center crossmember',))


fp, fq = installation()
sweep(*geometry(front), fp, fq, ('Automatic transmission (A750F)',
      'Transmission oil pan', 'Transmission mount', 'Transmission crossmember',
      'Oxygen sensor, between catalyst bricks R'))
rear_motion()
print('Driveline OK at 36 spin angles and', len(rig.STEP), 'rear heights')
