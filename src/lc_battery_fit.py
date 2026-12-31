"""Owner scan registration, left front bay. Vehicle axes, mm.

Phone depth and rectified views 1498, 1512 and 3640 constrain visible
surfaces. The hidden tray, feet, internal layout and cable routing are
estimates. Keep the washer inlet, apron, engine and starter anchors fixed.
"""
from contextlib import contextmanager

BAT=(-468,-310,410,658)
BASE,TOP=881,1089
POS=(BAT[1]-29,BAT[2]+32)
NEG=(BAT[1]-29,BAT[3]-32)
DELTA=(POS[0]+296,POS[1]-418,TOP-1056)

def link(p):
    return tuple(a+b for a,b in zip(p,DELTA))

@contextmanager
def install(link_block=True):
    # Carry every cutter and its part through the same placement before
    # evaluation. The main box's short edge now runs fore to aft.
    import bpy
    from mathutils import Matrix
    from lc_lib import to_b
    before=set(bpy.data.objects)
    yield
    if link_block:
        move=Matrix.Translation(to_b(DELTA))
    else:
        move=(Matrix.Translation(to_b((-179,616,1114))) @
              Matrix(((0,.67,0,0),(-.82,0,0,0),(0,0,.83,0),(0,0,0,1))) @
              Matrix.Translation(to_b((20,-630,-1103))))
    for o in bpy.data.objects:
        if o not in before and o.type=='MESH':
            o.matrix_world=move @ o.matrix_basis
