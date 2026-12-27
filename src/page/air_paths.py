"""Build the refrigerant overlays from the installed parts.

Switch and condenser blocks are continuous in the flow overlay. Their aluminum
pipe meshes stop at the external faces. Rear suction flows toward the firewall.
"""

def circuit(lines):
    R={}
    MAP={}
    for name,points in lines.items():
        rear=', rear' in name
        liquid='liquid tube' in name
        low='suction' in name
        MAP[name]=('r' if rear else 'l' if 'pressure switch' in name else 'f') if liquid else (
                    ('t' if rear else 's') if low else 'd')
        if low and rear:points=points[::-1]
        R[name]=[list(p) for p in points]

    # Explicit drawing through the condenser outlet and switch manifold.
    outlet=R['A/C liquid tube, condenser to pressure switch']
    outlet.insert(0,[-647,342,604])
    outlet.extend([[-560,486,770],[-560,500,770]])
    hx=-647
    R['condenser, upper']=[[hx,-342,1036],[hx,-342,1000],[hx,342,1000],
                          [hx,342,900],[hx,-342,900]]
    MAP['condenser, upper']='d'
    R['condenser, lower']=[[hx,-342,900],[hx,-342,780],[hx,342,780],
                          [hx,342,720],[hx,-342,720],[hx,-342,640],[hx,342,640],[hx,342,604]]
    MAP['condenser, lower']='l'
    # Illustrative flow through physically modeled inlet and return
    # pads. The U-shaped paths across each fin stack are simplified.
    R['front evaporator']=[[576,-351,984],[679,-351,984],[703,-351,984],[703,-310,984],
       [703,-310,1087],[868,-310,1087],[868,-310,846],[718,-310,846],
       [718,-257,846],[718,-257,1087],[703,-257,1087],[703,-257,1016],
       [703,-351,1016],[679,-351,1016],[576,-351,1016]]
    MAP['front evaporator']='e'
    R['rear evaporator']=[[3390,-854,799],[3390,-811,817],[3360,-802,829],[3333,-797,860],
       [3317,-797,889],[3317,-797,950],[3322,-792,960],[3322,-779,980],[3322,-779,1040],
       [3328,-775,1056],[3404,-775,1056],[3404,-771,855],[3404,-807,855],[3404,-800,1056],
       [3353,-800,1056],[3347,-779,1040],[3347,-779,980],[3347,-759,955],[3332,-752,942],
       [3317,-762,930],[3317,-762,889],[3340,-762,870],[3366,-762,830],[3373,-765,821],
       [3414,-803,816],[3414,-854,799]]
    MAP['rear evaporator']='q'
    return R,MAP
