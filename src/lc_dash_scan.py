"""Owner's 2006 UZJ100L. Center stack installation in vehicle millimeters.

The cabin depth samples were registered to the fixed dash, with no change in
scale. The exposed face assembly sat too low. Join the new visible stations
to the original concealed rear seats, clip slots and duct mouths together.
The shift linkage and the console fastener datums are independent of this fit.
"""
import numpy as np

STACK={
    'Instrument panel','Center register L','Center register R',
    'Center cluster integration switch No.1','Antenna switch knob',
    'Hazard warning switch knob','Center differential lock switch',
    'Integration control knobs','Integration control board',
    'Integration control housing','A/C control assembly',
    'Multi-display (navigation)','Radio receiver',
    'Radio receiver bracket L','Radio receiver bracket R',
    'Heater to register duct No.3','Heater to register duct No.4',
}

def lift(x,y,z):
    # Height changes fitted to the dial centers, hazard, vent thumb wheels
    # and climate keys in frames 123, 174 and 991. Preserve knob proportions.
    dz=np.interp(z,[900,902,1007,1040],[0,28,28,38])
    # Rear plug banks (C28, radio, amplifier and display) remain on their
    # original mating planes. Ease the return into the fixed panel, meter
    # hood, glove box and floor console instead of lifting the whole dash.
    width=np.clip((np.where(y>0,188,211)-np.abs(y))/np.where(y>0,1.75,23),0,1)
    rear=np.clip((x-979)/29,0,1)
    return dz*width*rear

def install():
    import bpy
    for o in bpy.data.objects:
        if o.type!='MESH' or o.get('pid') not in STACK or o.get('scan_dash'):continue
        points=np.empty((len(o.data.vertices),3))
        o.data.vertices.foreach_get('co',points.ravel())
        y,x,z=(points*1000).T
        dz=lift(x,y,z)
        n=o['pid']
        if n=='Instrument panel':
            # The hood spans the entire opening. Keep it rigid all the
            # way to its front lip. The driver's cheek turns down inside
            # the fixed meter cluster end wall at y=186.6 mm.
            dz[(z>1160)&(abs(y)<186)&(x>945)]=38.
            # Feather the upper pad across the fixed meter and passenger
            # sections. The forward crown starts higher than the arch.
            crown=(z>1218)&(x<1020)&(x>945)
            dz[crown]=26*np.interp(y[crown],[-216,-160,146,190],[0,1,1,0])
            jamb=(y>185.4)&(y<195)&(x>1076)&(z>1000)&(z<1040)
            dz[jamb]=0.
            points[jamb,0]=np.interp(y[jamb],[185.4,186.75,191.4],[186.24,186.36,186.52])*.001
        if n=='Multi-display (navigation)':
            # M5–M7 and the cast rear case stay below the amplifier.
            dz[(x<1063)&(z<1110.8)&(abs(y)<87)]=0.
        points[:,2]+=dz*.001
        o.data.vertices.foreach_set('co',points.ravel())
        o.data.update()
        o['scan_dash']=True
