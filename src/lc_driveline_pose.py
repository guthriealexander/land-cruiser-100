"""Install the 2UZ/A750F/HF2A driveline. Body coordinates are mm, +X aft.

The model has estimated section lengths. The bearing train, clutch packs,
oil pump and V2 gears stay rigid. Only the outboard extension necks, prop
tubes, rubber support and exposed shift links change span. Differential
pinions, passenger compartment and crossmember stay on their own datums.
"""

# Already built in installed space. Include the complete articulated joints,
# so their trunnions, cups and shaft axes all agree at normal ride height.
BUILT = ('Front propeller shaft', 'Rear propeller shaft')
FITTED = {'Transmission mount', 'Transmission shift control rod',
          'Transfer shift lever rod'}
FIXED = ('Transmission oil cooler', 'Front differential', 'Rear differential',
         'Center differential lock relay', 'Shift lock control ECU',
         'Pattern select switch')


def install(o, n):
    """Translate a fused mesh once, after the frame has been lowered."""
    import lc_lib
    from lc_powertrain import TRANS, TRANSFER, REAR_OUT
    from mathutils import Matrix

    if lc_lib.REG.get(n, {}).get('asm') != 'Driveline':
        return False
    base = n[:-2] if n.endswith((' L', ' R')) else n
    if base.startswith(FIXED + BUILT) or base in FITTED:
        return False
    if base == 'Transfer rear output flange':
        dx = REAR_OUT
    elif base.startswith(('Transfer ', 'Center differential ', 'High and low ')):
        dx = TRANSFER
    else:
        dx = TRANS
    # lc_lib.to_b swaps truck X/Y and converts millimetres to metres.
    o.data.transform(Matrix.Translation((0., dx * .001, 0.)))
    o.data.update()
    return True
