"""US 2006 2UZ-FE / A750F / HF2A installation, in vehicle mm (+x aft).

Native mechanical coordinates describe individual parts on the bench.
Install the assembled parts once after the AHC frame-height correction.
This common registration also drives route exports and the live diagrams.
The translations are offsets from the previous tracing, not Toyota specs.
See knowledge/ENGINE-FIT.md for constraints and remaining uncertainty.
"""
ENGINE = 60.
TRANS = 60.
TRANSFER = 60.
FRONT_OUT = 25.
REAR_OUT = 70.
EXHAUST_FRONT = ENGINE
EXHAUST_REAR = 0.

EC = ('Camshaft position sensor', 'Crankshaft position sensor',
      'Knock sensor', 'Oil pressure sender', 'VVT sensor')
AT = ('Input speed sensor (NT)', 'Output speed sensor (SP2)',
      'Neutral start switch', 'Transmission solenoid plug (E1)')
TC = ('Transfer L position switch', 'Transfer neutral position switch',
      'Center differential lock indicator switch', 'No.1 vehicle speed sensor')
ENGINE_LOOM = ('Connector EC1','Connector EC2','Ground point ED',
               'Ground point EN','Ground point EO')
AT_LOOM = ('Connector EB1','Connector EB2','Connector EB3')
FUEL = ('Front fuel pipe','Fuel delivery pipe and injectors','Fuel pressure ',
        'Injector insulators','Purge valve (VSV for EVAP)','Fuel return pipe',
        'EVAP hose, purge valve to manifold','EVAP service port',
        'Fuel return and EVAP hose clips')
PS = tuple('Power steering '+s for s in ('pump','air control valve',
       'flow control valve','valve spring','port O-ring','suction port union',
       'pressure port union','idle-up hoses'))
EM = ('Exhaust manifold','Air injection rail','Air-fuel ratio sensor',
      'Exhaust pipe gasket, front')

def rigid(name, assembly):
    """Longitudinal correction of a complete rigid selection. See also flex()."""
    if assembly in ('Engine','Ignition','Air injection'):
        return ENGINE
    if assembly == 'Intake' and not name.startswith(('Air cleaner','Air flow meter')):
        # The inlet cuff is built in engine coordinates from its fixed chassis end.
        return ENGINE
    if assembly == 'Starting' and name.startswith('Starter ') and name != 'Starter relay':
        return ENGINE
    if assembly == 'Cooling' and not name.startswith(('Radiator','Heater','Fan shroud')):
        return ENGINE
    if assembly == 'Charging' and name.startswith('Alternator'):
        return ENGINE
    if assembly == 'Air conditioning' and name.startswith(('A/C clutch','A/C compressor')):
        return ENGINE
    if assembly == 'Steering' and name.startswith(PS):
        return ENGINE
    if assembly == 'Fuel' and (name.startswith(FUEL) or name=='Fuel return hose'):
        return ENGINE
    if assembly == 'Exhaust' and name.startswith(EM):
        return EXHAUST_FRONT
    if assembly == 'Engine electrical':
        if name.startswith(EC):return ENGINE
        if name in AT:return TRANS
        if name in TC:return TRANSFER
    if assembly == 'Wiring':
        if name in ENGINE_LOOM:return ENGINE
        if name in AT_LOOM:return TRANS
    if name.startswith('Transmission oil cooler tube '):
        return TRANS
    return 0.

# Mixed routes are swept in the local frame of the assembly they start
# on. Offset the opposite end before generating the round bore and clips.
HOSES=('Power steering pressure hose','Power steering suction hose',
       'Fuel main hose','Fuel return hose, to the frame',
       'EVAP line, canister to purge valve')

def mount(name,assembly):
    if name in HOSES:return ENGINE
    if name.startswith('Transmission oil cooler pipe,'):return TRANS
    return rigid(name,assembly)

def guide(name,assembly,route):
    return line(name,assembly,route)-[mount(name,assembly),0.,0.]

def ramp(t):
    import numpy as np
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def exhaust(x):
    # Keep the downpipe flanges, welds and catalyst necks round.
    return EXHAUST_FRONT*(1.-ramp((x-330.)/237.))

def flex(name,x,y,z):
    """Offsets along fitted routes. End fittings/clamps translate as solid units."""
    if name in ('Exhaust front pipe L','Exhaust front pipe R'):
        return exhaust(x)
    if name.startswith('Transmission oil cooler pipe,'):
        return TRANS*ramp((x+432.)/165.)
    if name=='Fuel main hose':
        return ENGINE*(1.-ramp((y-279.)/77.))
    if name in ('Fuel return hose, to the frame','EVAP line, canister to purge valve'):
        # Return hose doubles back across the top of the bank before
        # it drops to the sill. Keep the run beside the booster fixed.
        return ENGINE*ramp((z-915.)/55.)*(1.-ramp((x-65.)/196.)*ramp((y-379.)/32.))
    if name=='Power steering suction hose':
        return ENGINE*ramp((-x-56.)/173.)
    if name=='Power steering pressure hose':
        return ENGINE*ramp((z-509.)/86.)
    return None

def line(name,assembly,route):
    """Overlay from the same fitted route as the corresponding selection."""
    import numpy as np
    q=np.array(route,float)
    dx=flex(name,*q.T)
    q[:,0]+=rigid(name,assembly) if dx is None else dx
    return q

def filter_travel():
    """Offsets (vehicle mm) from the installed spin-on filter, through its door."""
    from math import hypot
    axis=(-.2,.95,-.07)
    unit=tuple(v/hypot(*axis) for v in axis)
    seat=(-281.+ENGINE,168.,606.)
    center=tuple(x+48*u for x,u in zip(seat,unit))
    route=[(0.,0.,0.),tuple(u*32 for u in unit)]
    for point in ((-367,235,518),(-399,224,326),(-399,224,186)):
        route.append(tuple(b-a for a,b in zip(center,point)))
    return route

def install():
    import bpy,lc_lib,lc_driveline_pose
    import numpy as np
    moved=0
    for o in bpy.data.objects:
        if o.type!='MESH' or 'pid' not in o or o.get('installed76'):continue
        name=o['pid']
        a=lc_lib.REG[name]['asm']
        if a=='Driveline' and not name.startswith('Transmission oil cooler'):
            if not lc_driveline_pose.install(o,name):continue
        else:
            dx=mount(name,a)
            if not dx:continue
            me=o.data
            xyz=np.empty(len(me.vertices)*3,dtype=np.float64)
            me.vertices.foreach_get('co',xyz)
            p=xyz.reshape(-1,3)
            if name=='V-bank cover' or name.startswith('V-bank cover bracket No.'):
                from lc_vcover import crown
                crown(p,name)
            p[:,1]+=dx/1000
            me.vertices.foreach_set('co',xyz)
            me.update()
        o['installed76']=True
        moved+=1
    print('powertrain parts registered in vehicle coordinates:',moved)
