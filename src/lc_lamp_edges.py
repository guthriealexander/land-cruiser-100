"""Estimated sealing lips at the headlamp ends and under the lamp.

The filler is separate from the light and moves forward with its own
returns. The ends of the upper weatherstrip travel with the hood.
"""
import numpy as np
from lc_lib import loft, part
from lc_mat import RUBBER


def filler():
    from lc_panels import FRW
    with part('Headlight filler','Front body','traced',15,out=(-1,0,0)):
        for upper in (True,False):
            y=np.r_[np.arange(452,812,5),np.arange(812,848,1.5)]
            height=853 if upper else 800
            ref=np.column_stack((y,np.full_like(y,height)))
            uv=FRW.inv(ref,(1,2),(0,FRW.uk[11]))
            x=FRW(uv)[:,0]
            d=np.interp(y,[470,660,740,800,820,832,846],[5.2,5.2,5.4,5.65,5.35,4.8,4.4])
            if upper:
                edge=np.interp(y,[465,500,700,811,820,824,832,842,847],
                    [857.5,857.5,857.65,858.1,858,856,849,848,848])
                base=851.0-np.maximum(0,856-edge)
                profile=[(-.7,0),(-.7,.44),(-1.2,.84),(-.7,.98),
                         (1.3,1),(2.8,.98),(2.9,.83),(.7,.78),(.5,.46),(.7,0)]
            else:
                edge=np.interp(y,[466,690,799,840,847],[797.65,797.75,797.85,798.05,799.25])
                base=np.full_like(y,802.0)
                profile=[(-.7,0),(-.6,.5),(-1.9,.9),(-1.8,1),(2.2,1),
                         (2.8,.9),(1,.6),(.6,0)]
            shapes=[np.c_[x+d+off,y,base+(edge-base)*u] for off,u in profile]
            loft('Filler edge',np.stack(shapes,axis=1),RUBBER,'Body',mirror=True,sharp=32)


def hood():
    from lc_hood import strip_line, surface
    with part('Headlamp cover to hood seal','Hood','estimated',31,out=(0,0,-1)):
        y=np.r_[724.82,np.arange(726,778,1.2),778.1,778.75,779.1,779.35,779.6,779.8,780.2,780.6,781.05,781.5,781.95,782.4]
        x,h,b=strip_line(y,True)
        x+=np.interp(y,[725,748,766,773,778,782.5],[0,0,-1.2,0,5,9])
        # Curl the end under the rounded corner of the hood.
        tip=np.array([778.1,778.75,779.1,779.35,779.6,779.8,780.2,780.6,781.05,781.5,781.95,782.4])
        x[-len(tip):]=[-597,-595,-593.5,-591.5,-589,-586,-580,-574,-568,-559,-547,-535]
        h=surface(x,y)[:,2]-np.interp(y,[725,752,756,777.5,778.1,778.75,779.35],[6.8,6.8,.75,.75,5,8.5,6.8])
        b=np.interp(y,[725,735,744,751,757,764,770,777,782.5],
                    [1065,1067,1069.5,1071.8,1071.7,1071.6,1071.85,1072.2,1074])
        b[-len(tip):]=[1072.1,1072,1072,1072,1072,1073.2,1082,1088.5,1091,1095,1101,1104]
        y[-len(tip):]-=np.interp(tip,[778.1,779.6,781,782.4],[0,.25,1.35,1])
        deflect=np.interp(y,[774,777,778.1,778.75,779.1,779.35,779.6],[0,0,.19,.48,.68,.81,.96])*np.pi/2
        sections=[]
        for d,u in [(-4,.03),(5,.03),(5,.17),(1,.2),(.8,.38),(-.6,.69),
                    (-.5,.87),(2,.95),(4,.95),(4,1),(1.8,1),(-2,.91),
                    (-2.5,.73),(-1,.35),(-1,.2),(-4,.16)]:
            dx=d*np.cos(deflect)
            dy=-d*np.sin(deflect)*.52
            top=h+.45*dx
            sections.append(np.c_[x+dx,y+dy,top+(b-top)*u])
        rings=np.stack(sections,axis=1)
        for side in (1,-1):
            loft('Weatherstrip end',rings*[1,side,1],RUBBER,'Engine bay',sharp=32)
