"""Project the real wiring geometry onto the Toyota connector faces.

Run python -B src/tests/connector_orientation.py from the project root.
Uses NumPy (also included in Blender), no scene, exports or source PDFs.
"""
import ast
import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np

SRC = Path(__file__).resolve().parents[1]
CAV = json.loads((SRC / 'page' / 'connectors.json').read_text('utf-8'))
X, Y, Z = np.eye(3)


def definitions(module, names, **extra):
    """Load selected geometry functions and data without running Blender setup."""
    path = SRC / ('lc_' + module + '.py')
    tree = ast.parse(path.read_text('utf-8-sig'))
    keep = set(names.split())
    ns = dict(np=np, X=X, Y=Y, Z=Z, CAV=CAV, WH=None, BLUE=None, GR=None,
              GRAY=None, BLACK=None, WHITE=None, G='Wiring', **extra)
    body = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            name = node.name
        elif isinstance(node, (ast.Assign, ast.AugAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            name = getattr(target, 'id', None)
        else:
            continue
        if name in keep:
            body.append(node)
    tree.body = body
    exec(compile(tree, str(path), 'exec'), ns)
    return SimpleNamespace(**{name: ns[name] for name in keep})


plugs = definitions('connectors', '_FRAME_ENTRY frame centers')
plugs.CAV = CAV
to_b = definitions('lib', 'to_b').to_b


def scene(v):
    # Vehicle mm to Blender, then the glTF Y-up rotation. Do not infer
    # screen right from the vehicle axes, which are left handed.
    x, y, z = to_b(v) * 1000
    return np.array((x, z, -y))


def project(code, which, frame, points):
    """Looking into the wire entry with the latch up reverses EWD left/right."""
    origin = frame(0, 0, 0)
    up = scene(frame(0, 1, 0) - origin)
    gaze = scene(origin - frame(0, 0, 1))
    right = np.cross(gaze, up)
    pins = CAV[code][0][2 + which]
    assert len(pins) == len(points), code
    uv = np.array([pin[1:] for pin in pins], dtype=float)
    uv -= (uv.min(axis=0) + uv.max(axis=0)) / 2
    positions = {}
    for (number, *_), expected, xy in zip(pins, uv, points):
        p = frame(*xy, 0) - origin
        # Toyota SVG x increases right, y increases down.
        actual = np.array([scene(p) @ right, scene(p) @ up])
        assert np.all(actual * expected <= 1e-8), (code, which, number, actual)
        assert np.all((abs(expected) < 1e-8) | (abs(actual) > 1e-8)), (code, number)
        positions[number] = p
    return positions


def harnesses():
    kick = definitions('kick_looms', 'BANK side door_frame')
    dash = definitions('dash_centers', 'FIXED INLINE')
    floor = definitions('floor_junctions', 'BB_U BB_V BANK')
    roof = definitions('navroof', 'BANK END')
    tail = definitions('tail_leads', 'BANK')
    frames = {'T20': (Z, X, 9.7, 13)}
    for module in ('av', 'console_audio'):
        for code, (_, sign, w, h, *_) in definitions(module, 'DEV').DEV.items():
            frames[code] = (sign * Y, Z, w - 3.3, h - 3)
    for code, (_, _, w, h, _) in kick.BANK.items():
        sign = kick.side(code)
        frames[code] = (-sign * X, -sign * Y, w - 3.75, h - 3)
    for code in ('IC2', 'IY2'):
        _, u, v, w, h, _ = kick.door_frame(code)
        frames[code] = (u, v, w - 3.3, h - 3)
    for code in ('BA3', 'BC3', 'BA4', 'BC4'):
        frames[code] = (-Y, X, .72 * (28 if code.endswith('3') else 24), .724 * 22)
    inline = {k: dash.FIXED[k] for k in dash.INLINE}
    for code, (_, u, v, w, h, *_) in {**inline, **floor.BANK, **roof.BANK, **roof.END}.items():
        frames[code] = (u, v, w - 3.3, h - 3)
    for code, (u, v, w, h, _) in tail.BANK.items():
        frames[code] = (u, v, w - 3.3, h - 3)
    assert set(frames) <= plugs._FRAME_ENTRY, set(frames) - plugs._FRAME_ENTRY
    count = pairs = 0
    for code, (u, v, w, h) in frames.items():
        views = []
        for which, pins in enumerate(CAV[code][0][2:]):
            f = plugs.frame((0, 0, 0), u if which == 0 else -u, v)
            points, _ = plugs.centers(code, w, h, which)
            views.append(project(code, which, f, points))
            count += len(pins)
        if len(views) == 2:
            a, b = views
            assert a.keys() == b.keys(), code
            # Toyota labels may be offset slightly between drawings.
            for i, point in a.items():
                nearest = min(b, key=lambda k: np.linalg.norm(point - b[k]))
                assert i == nearest, (code, i, nearest)
            pairs += 1
    # Cowl plug backs use the opposite basis from plugs.frame.
    for code, sign in [('2K', 1), ('3K', -1)]:
        def cowl(x, y, z):
            return np.array((-sign * x, -sign * z, y))
        project(code, 0, cowl, plugs.centers(code, 47.5, 28)[0])
    print(len(frames), 'connectors,', count, 'cavities,', pairs, 'mated pairs and both cowl plugs passed')


def accessories():
    # EM0011U POS 1, CIL 1, ILL 3 and AS-NS 4, ordered by cavity number.
    colors = {'P4': 'W-B G-R', 'P9': 'W-B G-R', 'C10': 'W-B GR',
              'C11': 'W-G G', 'A29': 'G W-G', 'W4': 'L-B L-W L-R L-Y'}
    # On C10/P4 the bridge follows the diagonal between the blade pockets.
    # The locator pair occupies the other diagonal. Capture the actual
    # coordinates sent to Blender at both the fixed and detachable halves.
    shapes = {}
    entries = []

    def geometry(name, sections, *args, **kwargs):
        if name in ('key bridge', 'locator', 'spade', 'blade pocket'):
            shapes.setdefault(name, []).append(np.array(sections[0]))

    def skip(*args, **kwargs):
        pass

    parts = SimpleNamespace(**vars(plugs), INK=None, TAPE=None, INS=None, collar=skip)
    api = definitions('accessory_wire', 'DEV cavities socket branch', plugs=parts,
                      BRASS=None, rrect=definitions('frame', 'rrect', math=math).rrect,
                      curve=lambda path, step: path, loft=geometry, tube=geometry, cut=skip,
                      lead=lambda name, path, *args: entries.append(path[0]))
    for code, expected in colors.items():
        f, pins = api.cavities(code)
        leads = api.DEV[code][3]
        assert [leads[k] for k in sorted(pins)] == expected.split(), code
        project(code, 0, f, [pins[p[0]] for p in CAV[code][0][2]])
        if code in ('P4', 'C10'):
            entries.clear()
            shapes.clear()
            api.socket(code)
            api.branch(code, [f(0, 0, 38)], 2.6)
            center = f(0, 0, 0)
            u = f(1, 0, 0) - center
            bridge = shapes['key bridge'][0] - center
            locators = np.array(shapes['locator']) - center
            assert (bridge @ u) @ (bridge @ Z) < 0, code
            assert (locators @ u) @ (locators @ Z) > 0, code
            assert len(entries) == len(shapes['spade']) == len(shapes['blade pocket']) == 2, code
            for blade, pocket in zip(shapes['spade'], shapes['blade pocket']):
                for axis in (u, Z):
                    assert np.isclose(min(blade @ axis) - min(pocket @ axis), .25), code
                    assert np.isclose(max(pocket @ axis) - max(blade @ axis), .25), code
            for entry, spade in zip(entries, shapes['spade']):
                offset = entry - spade.mean(axis=0)
                assert np.allclose([offset @ u, offset @ Z], 0), code
    print(len(colors), 'accessory plugs passed')


def doors():
    # Capture the centers and insulation colors generated by breakout().
    samples = {}
    palette = {}

    def tube(name, points, radius, color, group, segments, side, **kwargs):
        if name == 'terminal lead':
            samples[side].append([points[-1], color])
        elif name == 'tracer':
            samples[side][-1][1] += '-' + color

    api = definitions('door_looms', 'PINS COLORS breakout', tube=tube,
                      run=lambda *args: None, CONDUCTORS=palette)
    for pair in api.COLORS.values():
        for row in pair:
            for color in row.replace('-', ' ').split():
                palette[color] = color
    count = 0
    for tag, colors in api.COLORS.items():
        c, axis, sign, rows = api.PINS[tag]
        k = 'xyz'.index(axis)
        direction = -sign * np.eye(3)[k]
        _, up = np.delete(np.eye(3), k, axis=0)
        center = np.asarray(c) + direction * 9.1
        samples.update(L=[], R=[])
        api.breakout(tag, [center + 15 * direction], 2.)
        for side, row in zip(('L', 'R'), colors):
            mirror = np.array((1, 1 if side == 'L' else -1, 1))
            vertical = scene(up * mirror)
            right = np.cross(scene(-direction * mirror), vertical)
            assert len(samples[side]) == sum(rows), (tag, side)
            if tag == 'Ftweeter':
                # T13 and T14 go 2,1 at the mating face, positive first.
                assert row == ('P V' if side == 'L' else 'LG L'), (tag, side)
            n = 0
            for j, width in enumerate(rows):
                for i in range(width):
                    point, color = samples[side][n]
                    delta = scene((point - center) * mirror)
                    expected = [(width - 1) / 2 - i, (len(rows) - 1) / 2 - j]
                    actual = [delta @ right / 3.05, delta @ vertical / 3.6]
                    assert np.allclose(actual, expected), (tag, side, i, j, actual)
                    assert color == row.split()[n], (tag, side, n, color)
                    n += 1
            count += n
    print(count, 'door harness leads passed')


if __name__ == '__main__':
    harnesses()
    accessories()
    doors()
