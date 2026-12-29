"""Three helve studies. The cam and follower share a plane in front of the arm."""
from math import sin, cos, radians, tau, pi
from functools import partial
from . import Part, Joint, Socket, Spring, Spin
from math import atan2, hypot

F = (0, -1, 0)
PIVOT = (-.53, 0, .16)
SEAT = (-.76, 0, -.20)
ANGLE = radians(26)
BASE = -1.36
PLANE = -.70
RADIUS = .12


LIFT_START = .375
STRIKE = 4/32
FOLLOWER = (-.78, -.43, .206)


def lift(t):
    u = (t-LIFT_START)/(1-LIFT_START)
    return ANGLE*u*u*(3-2*u)


def swing(t):
    t %= 1
    if t < STRIKE:
        return ANGLE*(1-(t/STRIKE)**2)
    for start, duration, height in ((STRIKE, .125, .105), (.25, .0625, .022)):
        if t < start+duration:
            u = (t-start)/duration
            return ANGLE*height*4*u*(1-u)
    return 0 if t < LIFT_START else lift(t)


class Rock:
    def angle(self, phase):
        return swing(phase)


class LevelCup:
    def angle(self, phase):
        a = swing(phase)
        u, _, v = SEAT
        dx = u*(cos(a)-cos(ANGLE)) - v*(sin(a)-sin(ANGLE))
        dz = PIVOT[2]+1.25+u*sin(a)+v*cos(a)
        return -a-atan2(dx,dz)


def ramp():
    """Offset the follower path inward by one roller radius in wheel coordinates."""
    u, _, v = FOLLOWER
    def path(t):
        a = lift(t)
        x = u*(cos(a)-cos(ANGLE))-v*(sin(a)-sin(ANGLE))
        z = PIVOT[2]-.86+u*sin(a)+v*cos(a)
        return (x*cos(tau*t)+z*sin(tau*t), z*cos(tau*t)-x*sin(tau*t))

    outside, inside = [], []
    for i in range(121):
        t = LIFT_START + (1-LIFT_START)*i/120
        x, z = path(t)
        l, b = path(t-.00001)
        r, h = path(t+.00001)
        dx, dz = r-l, h-b
        k = (RADIUS+.0005)/hypot(dx,dz)
        x, z = x+k*dz, z-k*dx
        outside.append((x,z))
        inside.append((.294*x/hypot(x,z),.294*z/hypot(x,z)))
    return outside[::-1]+inside


def polish(p):
    """Keep the library's broad sky reflection, without axial grain on flat dies."""
    if p.iron is p.black:  # clay palette
        return p.iron
    if not hasattr(p, "helve_polish"):
        mat = p.burnished.copy()
        mat.name = "Smooth contact steel"
        tree = mat.node_tree
        shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
        for key, value in (("Base Color", (.38,.41,.44,1)), ("Roughness", .18),
                           ("Emission Strength", .88)):
            socket = shader.inputs[key]
            for link in list(socket.links):
                tree.links.remove(link)
            socket.default_value = value
        p.helve_polish = mat
    return p.helve_polish


def octagon(p, name, center, width, depth, height, clip=.105):
    from core.ironwork import extrude, UP
    a, b, k = width/2, depth/2, clip
    outline = [(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),
               (a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]
    extrude(name, center, outline, height, {"Bed":p.black,"Saddle foot":p.black,
            "Die socket":p.black,"Work insert":polish(p),"Broad die":polish(p),
            "Bolster":p.black}.get(name,p.sand_cast), .02, edge=p.wear, axis=UP)


def bolt(p, x, y, z, radius=.06):
    from core.ironwork import cylinder
    cylinder("Bolt", (x,y,z), radius, .055, p.wear, F, 6)


def head(p, style):
    from core.ironwork import box
    x = 1.62
    if style == 1:
        octagon(p,"Forged block",(x,0,.015),.76,.76,.93)
        octagon(p,"Cap band",(x,0,.40),.82,.81,.14)
        octagon(p,"Lower band",(x,0,-.39),.82,.81,.14)
        octagon(p,"Striking bit",(x,0,-.56),.60,.64,.20,.07)
        for u in (-.16,.16):
            bolt(p,x+u,-.393,0,.074)
    elif style == 2:
        octagon(p,"Poll",(x,0,.22),.65,.69,.55)
        octagon(p,"Shoulder",(x,0,-.15),.89,.84,.39,.13)
        octagon(p,"Die socket",(x,0,-.414),.75,.72,.14)
        octagon(p,"Broad die",(x,0,-.572),.81,.76,.176)
        box("Key",(x,-.43,-.14),(.37,.065,.10),p.wear)
    else:
        octagon(p,"Sledge",(x,0,-.035),.69,.77,1.09,.09)
        octagon(p,"Cinch",(x,0,0),.83,.88,.35)
        octagon(p,"Face",(x,0,-.61),.64,.72,.10)
        bolt(p,x,-.46,0,.121)


def arm(style, follower, p, *, reinforced=False, tool=head):
    from core.ironwork import cylinder, extrude, box
    m = p.sand_cast
    extrude("Helve",(0,0,0),[(-.94,-.145),(-.27,-.15),(0,-.20),(.38,-.115),
            (1.42,-.16),(1.42,.16),(.43,.105),(0,.20),(-.94,.145)],.36,p.honed,.025,p.wear)
    if style == 2:
        box("Web stiffener",(.74,-.19,0),(.96,.065,.085),m)
    for x in ([1.06,1.17] if style == 1 else [1.11]):
        box("Socket strap",(x,0,0),(.08 if style == 1 else .15,.46,.37),p.black,.018)
    cylinder("Hinge boss",(0,0,0),.26,.55,p.black,F)
    if not reinforced:
        cylinder("Lock washer",(0,-.30,0),.19,.054,m,F)
        bolt(p,0,-.351,0,.122)
    cylinder("Tail eye",SEAT,.16,.40,m,F)
    x, y, z = follower
    cylinder("Follower boss",(x,0,z),.147,.39,m,F)
    cylinder("Stud",(x,(y+.13-.195)/2,z),.083,-y-.325,polish(p),F)
    tool(p,2 if reinforced else style)


def seat(p):
    from core.ironwork import cylinder, box
    m = p.sand_cast
    cylinder("Spring cup",(0,0,-.21),.397,.09,polish(p),sides=40,bevel=.014)
    cylinder("Cup shoulder",(0,0,-.178),.31,.036,p.wear)
    for y in (-.247,.247):
        box("Fork lug",(0,y,-.08),(.32,.083,.19),p.black,.019)
        cylinder("Fork crown",(0,y,0),.16,.083,m,F)
    cylinder("Clevis pin",(0,0,0),.085,.62,polish(p),F)
    bolt(p,0,-.32,0,.104)


def roller(p):
    from core.ironwork import cylinder
    cylinder("Follower roller",(0,0,0),RADIUS,.26,polish(p),F,48)
    bolt(p,0,-.15,0,.062)


def rotor(style, reach, p, *, cam=False):
    from core.ironwork import cylinder, ring, bar, extrude
    m = p.sand_cast
    if style == 2:
        # A short constant-radius dwell at the nose, then a steep release.
        profile = []
        for i in range(81):
            t = i/80
            a = pi/2 + .16 + t*(tau-.11)
            r = .173 + (reach-.173)*min(1,max(0,(t-.36)/.58))
            profile.append((r*cos(a),r*sin(a)))
        extrude("Drop cam",(0,0,0),profile,.17,m,.013)
        for x,z in ((.13,.20),(.10,.39),(.235,.04)):
            bolt(p,x,-.10,z,.043)
    else:
        sign = -1 if style == 3 else 1
        r = .295 if style == 1 else .32
        ring("Flywheel",(0,0,0),r,r-.074,.14,m,F,.012)
        for i in range(5):
            a = tau*i/5 + pi/2
            bar("Spoke",(0,0,0),(r*.89*cos(a),0,r*.89*sin(a)),.061,.075,p.black)
        if cam:
            # Divide the existing profile into a scaled web and a bright running track.
            outline = ramp()
            half = len(outline)//2
            outer, inner = outline[:half], outline[half:]
            seam = [(x*(1-.032/hypot(x,z)),z*(1-.032/hypot(x,z))) for x,z in outer]
            extrude("Lifting cam",(0,0,0),seam+inner,.128,p.black,.002)
            extrude("Cam track",(0,0,0),outer+seam[::-1],.128,polish(p),.002)
            # Shaft in rotor space so its grain turns with the wheel.
            cylinder("Shaft",(0,.54125,0),.099,.7775,p.sand_cast,F)
        tip = sign*(reach-.096)
        bar("Trip finger",(0,-.098,0),(0,-.098,tip),.143,.092,p.sand_cast,.016,p.wear)
        cylinder("Trip nose",(0,0,tip),.096,.29,polish(p),F,48)
        bolt(p,0,-.16,tip,.046)
    cylinder("Wheel boss",(0,0,0),.128,.305,p.black,F)
    bolt(p,0,-.175,0,.083)


def anvil(style, p):
    from core.ironwork import extrude, box, cylinder
    m = p.sand_cast
    x = 1.09
    if style == 1:
        edge = [(.49,-1.25),(.49,-1.18),(.32,-1.02),(.30,-.86),
                (.46,-.74),(.46,-.65)]
        extrude("Swaged bolster",(x,0,0),edge+[(-u,z) for u,z in reversed(edge)],.78,m,.032)
        octagon(p,"Die table",(x,0,-.58),.98,.91,.16)
        box("Retaining key",(x,-.41,-.91),(.41,.075,.10),m)
    elif style == 2:
        cylinder("Anvil casting",(x,0,-.975),.45,.57,m,sides=10,bevel=.032)
        cylinder("Flange",(x,0,-1.22),.55,.145,p.black,sides=12)
        for i in range(8):
            a = tau*i/8
            cylinder("Tie rod",(x+.448*cos(a),.448*sin(a),-.915),.046,.52,p.wear,sides=8)
        octagon(p,"Bolster",(x,0,-.702),1.01,.99,.165,.19)
        octagon(p,"Work insert",(x,0,-.56),.78,.71,.12)
    else:
        edge = [(.51,-1.27),(.34,-.86),(.34,-.66)]
        extrude("Battered plinth",(x,0,0),edge+[(-u,z) for u,z in reversed(edge)],.85,m,.033)
        for s in (-1,1):
            rib = [(s*u,z) for u,z in ((.19,-1.25),(.47,-1.25),(.31,-.715),(.19,-.715))]
            extrude("Gusset",(x,-.45,0),rib,.116,m,.018)
        octagon(p,"Die clamp",(x,0,-.65),1.02,.94,.15)
        octagon(p,"Work insert",(x,0,-.5375),.75,.76,.075)
        bolt(p,x,-.45,-.89,.095)
    octagon(p,"Anvil foot",(x,0,-1.30),1.13,1.06,.12)


def pedestal(p):
    """Two bearing cheeks straddle the moving boss. Flare away from the spring."""
    from core.ironwork import cylinder, extrude, box
    x, _, z = PIVOT
    m = p.sand_cast
    octagon(p, "Saddle foot", (-.275,0,BASE+.075), .88,1.21,.15,.08)
    for side in (-1, 1):
        y = side*.425
        profile = [(-.18,BASE+.12),(.48,BASE+.12),(.48,-1.11),
                   (.30,-.65),(.245,z),(-.245,z),(-.17,-.55)]
        extrude("Bearing cheek",(x,y,0),profile,.235,p.black,.027)
        extrude("Cast rib",(x,side*.54,0),
                [(.26,-1.22),(.40,-1.22),(.117,-.10),(.025,-.10)],.093,m,.016)
        cylinder("Bearing housing",(x,y,z),.286,.30,m,F,48,.019)
        cylinder("Retainer",(x,side*.597,z),.203,.058,polish(p),F,32,.009)
        cylinder("Pivot nut",(x,side*.655,z),.131,.077,p.wear,F,6,.011)
        cylinder("Anchor bolt",(.083,y,BASE+.19),.063,.081,p.wear,sides=6)
    box("Cross web",(-.31,0,-1.11),(.64,.74,.245),p.black,.024)


def frame(style, drive, foot, p, *, reinforced=False):
    from core.ironwork import box, bar, cylinder
    m = p.sand_cast
    octagon(p,"Bed",(0,.12,BASE-.08),3.55,1.50,.16,.16)
    anvil(2 if reinforced else style, p)
    cylinder("Spring base",(foot,0,-1.305),.405,.11,p.black,sides=40)
    if reinforced:
        pedestal(p)
    else:
        for x in (-.92,-.22):
            bar("Hinge standard",(x,.57,BASE),(-.53,.57,.16),.208,.28,m,.026)
        cylinder("Journal",(-.53,.53,.16),.265,.46,m,F)
        cylinder("Pivot",(-.53,.288,.16),.116,.026,m,F)
    x, y, z = drive
    box("Drive tower",(x,.70,(BASE+z)/2),(.26,.28,z-BASE),p.black,.03)
    cylinder("Bearing",(x,.66,z),.188,.35,m,F)
    if not reinforced:
        cylinder("Shaft",(x,(.50+y+.1525)/2,z),.099,.50-y-.1525,polish(p),F)
    if style == 3:
        bar("Brace",(x,.65,z),(-.69,.46,.30) if reinforced else (-.53,.65,.16),.17,.19,p.black,.018)


def study(style, *, reinforced=False):
    tail = style == 3
    point = FOLLOWER if tail else (.72,PLANE,-.198)
    u, _, v = point
    x = PIVOT[0] + u*cos(ANGLE) - v*sin(ANGLE)
    z = PIVOT[2] + u*sin(ANGLE) + v*cos(ANGLE)
    drive = (x,point[1],.86 if tail else -.48)
    reach = abs(z-drive[2])-RADIUS
    foot = PIVOT[0] + SEAT[0]*cos(ANGLE) - SEAT[2]*sin(ANGLE)
    cup = Part("Spring fork",seat,{"pin":Socket("pin",axis=F),
                                   "pan":Socket("spring",(0,0,-.255))})
    wheel = Part("Trip",partial(rotor,style,reach,cam=reinforced),{"shaft":Socket("shaft",axis=F)})
    shoe = Part("Roller",roller,{"stud":Socket("pin",axis=F)})
    beam = Part("Mallet",partial(arm,style,point,reinforced=reinforced),{
        "pin":Socket("pin",axis=F),"seat":Socket("pin",SEAT,F),
        "roller":Socket("pin",point,F)},(
        Joint("seat",cup,"pin",LevelCup()) if reinforced else Joint("seat",cup,"pin",roll=-ANGLE),Joint("roller",shoe,"stud")))
    spring = Spring(("base",),("pivot","seat","pan"),.601,.111,4,1.08,.605,"satin")
    return Part("Helve "+str(style),partial(frame,style,drive,foot,reinforced=reinforced),{
        "pivot":Socket("pin",PIVOT,F),"drive":Socket("shaft",drive,F),
        "base":Socket("spring",(foot,0,-1.25))},
        (Joint("pivot",beam,"pin",Rock()) if reinforced else Joint("pivot",beam,"pin",roll=ANGLE),
         Joint("drive",wheel,"shaft",Spin() if reinforced else None)),(spring,))


STUDIES = {name:study(i) for i,name in enumerate(
    ("helve-finger","helve-cam","helve-tail"),1)}
STUDIES["helve-saddle"] = study(3, reinforced=True)
