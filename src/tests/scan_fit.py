"""Check scan-based model changes, in vehicle mm. Model regression only.

blender -b out/work.blend --python-exit-code 1 -P src/tests/scan_fit.py
The same checks accept coordinates decoded from either shipped mesh set.
"""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import engine_fit as E
from lc_brake_pose import UNIT,BRAKE_OFFSET

def check():
    def center(n):
        p=E.geometry(n)[0]
        return (p.min(0)+p.max(0))/2
    cap=center('Brake fluid reservoir cap')
    error=np.linalg.norm(cap-[268,542,1188])
    print('Reservoir cap',cap.round(2),'distance from scan estimate',round(error,2))
    assert error<15
    cover='V-bank cover'
    cowl='Cowl top panel'
    def middle(n):
        p=E.geometry(n)[0]
        return p[(np.abs(p[:,1])<65)&(p[:,2]>1150),0]
    rear=middle(cover).max()
    edge=middle(cowl).min()
    print('Cover rear, cowl, plan gap',rear,edge,edge-rear)
    assert 65<edge-rear<81
    for n in (cowl,'Hood insulator','Dash panel (firewall)'):
        print('Surface distance',n,min(E.gap(n,cover),E.gap(cover,n)))
        assert not E.solid(cover).overlap(E.solid(n))
    for n,z in [('Hazard warning switch knob',1029),('Center differential lock switch',975),
                ('Integration control knobs',956.5),('Antenna switch knob',998)]:
        assert abs(center(n)[2]-z)<1,(n,center(n))
    for n,y in [('Center cluster integration switch No.1',122),('Center register R',-122)]:
        assert E.solid(n).find_nearest((1035,y,993.5))[-1]<.4,n
    lines=['Fuel main hose','Fuel return hose, to the frame','EVAP line, canister to purge valve',
           'A/C suction tube','A/C suction hose','A/C liquid tube, front feed',
           'A/C liquid tube, rear, beyond the condenser','A/C liquid tube clamps']
    harness='Engine room No.2 wire, left'
    tube=[n for n in E.parts if n.startswith('Brake tube, ')]
    assert len(tube)==4
    tests=[(a,b) for a in list(UNIT)+tube for b in lines+[harness]]
    tests.extend((harness,b) for b in lines)
    tests.extend(('Dash wire',n) for n in ['Heater to register duct No.4','Heater to register duct No.5',
                   'Radio receiver bracket R','Radio receiver'])
    for side in 'LR':
        stop='Fender to hood bumper '+side
        tests.extend((stop,n) for n in ('Hood panel','Hood inner panel'))
        assert E.gap(stop,'Hood panel')<1
    tests.append(('Negative battery cable','Rear washer hose, body'))
    for n in ('Front fender apron L','Battery'):
        assert E.gap('Negative battery cable',n)<1.2
    cap=center('AHC reservoir cap and cover')
    box='Engine room relay block (R/B)'
    loom='Engine room main wire'
    contact=min(E.gap(loom,box),E.gap(box,loom))
    print('Loom to main relay block',round(contact,2))
    assert contact<1.2
    battery=E.geometry('Battery')[0]
    fuse=E.geometry('Engine room R/B cover')[0]
    print('AHC cap',cap.round(1),'battery footprint',np.ptp(battery,axis=0)[:2].round(1),
          'relay lid footprint',np.ptp(fuse,axis=0)[:2].round(1))
    assert np.linalg.norm(cap-[268,-616,1203])<35,cap
    assert -500<battery[:,0].min()<-455 and np.ptp(battery[:,1])<275
    assert -215<center('Engine room R/B cover')[0]<-146 and np.ptp(fuse[:,0])<188
    # Original casting interfaces stay engaged on either side of the intake.
    for mate in ('Air cleaner cap','Throttle body'):
        duct='Intake air connector'
        gap=min(E.gap(duct,mate),E.gap(mate,duct))
        print('Duct to',mate,round(gap,3))
        assert gap<2.,(mate,gap)
    for n in ('AHC reservoir cap and cover','Battery','Engine room R/B cover','Intake air connector'):
        tests.extend((n,b) for b in ('Hood inner panel','Hood insulator'))
    tests.extend(('Radiator hose, upper',b) for b in ('Fan shroud','Engine wire','Alternator wire',
                  'Intake air connector','V-bank cover','A/C discharge hose'))
    tests.extend(('AHC fluid reservoir',b) for b in ('Intake air connector','Air cleaner cap','Engine room No.2 wire, right'))
    tests.extend(('Battery',b) for b in ('Engine room R/B cover','Washer jar cap','Radiator hose, upper'))
    bad=[]
    for a,b in tests:
        hits=E.solid(a).overlap(E.solid(b))
        if hits:
            p,f=E.geometry(a)
            loc=p[f[[i for i,j in hits]]].reshape(-1,3).mean(0)
            bad.append((a,b,len(hits),loc.round(1)))
    print('Collision tests',len(tests),'intersections',bad)
    assert not bad
    import lc_wiring as w,lc_m4,lc_abs_plugs as ap
    seen=set()
    for (_,r,a,_,b),path in zip(w.SEG,w.paths()):
        if b not in ('BF','A38','A39','A40','MP'):continue
        if b=='MP': target=np.array(lc_m4.F(0,0,67.5))+BRAKE_OFFSET
        else:target=np.array(ap.layout('A37' if b=='BF' else b)[0](0,0,ap.OPEN[b]))+BRAKE_OFFSET
        delta=np.linalg.norm(target-w.open_jacket(path,ap.OPEN.get(b,10.5))[-1])
        assert delta<.2,(b,delta)
        assert E.solid(harness).find_nearest(target)[-1]<8,(b,target)
        seen.add(b)
    assert len(seen)==5
    print('Scan fit passed')

if __name__=='__main__':check()
