"""Fresh clay constructions. Local Z points away from the die."""
from math import cos, sin, radians, tau
from . import Part, Joint, Socket, Spring

F = (0,-1,0)
ANGLE = radians(30)
STROKE = .64


def wheel(p):
    from core.ironwork import ring, cylinder, bar
    m = p.iron
    ring("Fly rim",(0,0,0),.55,.44,.17,m,F,.018)
    ring("Rim lip",(0,-.085,0),.54,.49,.035,m,F)
    for i in range(6):
        a = tau*i/6
        bar("Spoke",(0,0,0),(.47*cos(a),0,.47*sin(a)),.09,.10,m,.012)
    cylinder("Hub",(0,0,0),.155,.24,m,F)
    cylinder("Axle cap",(0,-.14,0),.105,.06,m,F,8)
    cylinder("Lifting roller",(0,-.21,.41),.09,.25,m,F)
    cylinder("Roller pin",(0,-.35,.41),.045,.05,m,F,6)


def drive(at):
    rotor = Part("Trip wheel",wheel,{"hub":Socket("shaft",axis=F)})
    return Socket("shaft",at,F), Joint("drive",rotor,"hub")


def anchor(p,x,z):
    from core.ironwork import cylinder, box
    box("Bearing pedestal",(x,.87,(z-1.2)/2),(.34,.25,z+1.2),p.iron,.032)
    cylinder("Bearing",(x,.84,z),.21,.30,p.iron,F)
    cylinder("Spindle",(x,.68,z),.085,.16,p.iron,F)


def linear(side=False, housed=False):
    from .piston import COIL
    from dataclasses import replace
    # A rear roller picks up the projecting heel. The rim clears the moving block.
    x = 0 if side or housed else .33
    offset = -1.12 if side else -1.02
    lift = (offset,.48,-.74)

    def ram(p):
        from core.ironwork import cylinder, box, extrude
        m=p.iron
        cylinder("Guide rod",(0,0,.82),.091,1.64,m)
        cylinder("Spring pan",(0,0,-.045),.367,.09,m)
        if housed:
            cylinder("Stamp weight",(0,0,-.315),.48,.45,m,sides=12,bevel=.04)
            cylinder("Neck",(0,0,-.55),.32,.08,m)
            cylinder("Shoe",(0,0,-.62),.39,.08,m,sides=12)
        else:
            extrude("Drop weight",(0,0,0),
                    [(-.36,-.54),(.36,-.54),(.49,-.41),(.49,-.19),
                     (.38,-.09),(-.38,-.09),(-.49,-.19),(-.49,-.41)],.73,m,.038)
            box("Die key",(0,0,-.55),(.54,.54,.08),m)
            box("Striking shoe",(0,0,-.62),(.69,.65,.08),m,.018)
            for u in (-.31,.31):
                cylinder("Cotter end",(u,-.38,-.31),.066,.055,m,F,6)
        if housed:
            cylinder("Air piston",(0,0,1.65),.389,.10,m,sides=48)
        else:
            box("Pickup heel",((offset-.43)/2,.205,-.17),(-offset-.23,.15,.14),m,.021)

    def frame(p):
        from core.ironwork import ring, cylinder, box, bar
        m=p.iron
        # Fixed crosshead stack follows the piston bush and wiper.
        for label,z,r,b,d in [
            ("Abutment",.72,.36,.104,.04),("Crosshead",.825,.39,.104,.17),
            ("Bush",.965,.204,.099,.11),("Wiper",1.038,.155,.097,.036)]:
            if housed and z > .92:
                continue
            ring(label,(0,0,z),r,b,d,m,bevel=.012)
        if housed:
            ring("Pressure jacket",(0,0,1.32),.55,.4,.82,m,(0,0,1),.034)
            for z in (.98,1.68):
                ring("Head flange",(0,0,z),.62,.40,.095,m)
            for i in range(8):
                a=tau*i/8
                cylinder("Tie bolt",(.57*cos(a),.57*sin(a),1.34),.043,.87,m,sides=8)
            cylinder("Bonnet",(0,0,1.79),.55,.12,m,sides=16,bevel=.03)

            cylinder("Inlet",( .63,0,1.14),.091,.21,m,(1,0,0))
            cylinder("Union",(.75,0,1.14),.13,.12,m,(1,0,0),6)
            box("Left standard",(-.72,.08,-.37),(.20,.28,2.48),m,.03)
            box("Bridge",(-.55,.08,.82),(.56,.32,.18),m)
            box("Return rib",(-.72,-.067,-.37),(.08,.06,2.48),m)
        box("Die bed",(0,0,-1.51),(1.07,.95,.20),m,.036)
        box("Work die",(0,0,-1.355),(.78,.74,.11),m,.02)
        if side:
            box("Slide bed",(-1.82,0,0),(.21,1,3.28),m,.036)
            for z in (-1.51,.825):
                box("Saddle",(-1.06,0,z),(1.46,.43,.19),m,.026)
            box("Back web",(-1.56,.88,-.74),(.45,.24,.32),m)
            box("Axle post",(-1.36,.85,-.74),(.58,.24,.29),m)
            box("Heel",(-1.82,.51,-.74),(.23,.98,.32),m)
        else:
            box("Sole",(0 if housed else -.47,.27,-1.69),(1.96 if housed else 2.18,1.54,.16),m,.034)
            bar("Raked spine",(.43,.72,-1.61),(.30,.72,.83),.31,.32,m,.04)
            box("Throat",(.16,.49,.825),(.57,.54,.17),m,.02)
            if housed:
                return
            box("Wheel post",(offset,.87,-1.17),(.31,.25,.89),m,.024)
        cylinder("Bearing",(offset,.83,-.74),.19,.28,m,F)
        cylinder("Spindle",(offset,.64,-.74),.08,.08,m,F)

    bearing,joint=drive(lift)
    head=Part("Tup",ram,{"axis":Socket("slide"),"pan":Socket("spring")})
    coil=replace(COIL,lower=("guide","pan"),upper=("crown",),relaxed=1.36)
    body=Part("Stamp",frame,{"guide":Socket("slide"),"drive":bearing,
              "crown":Socket("spring",(0,0,.70)),"base":Socket("mount")},
              (Joint("guide",head,"axis"),) + (() if housed else (joint,)),(coil,))
    return Part("Side ram" if side else "Cylinder" if housed else "Upright",None,
                {"bed":Socket("mount",(x,0,.82 if side else 0),(-1,0,0) if side else (0,0,1))},
                (Joint("bed",body,"base"),))


def helve(p):
    from core.ironwork import cylinder, box, extrude, ring
    m=p.iron
    extrude("Forged helve",(0,0,0),[(-.89,-.12),(1.47,-.12),(1.47,.16),
            (.37,.10),(0,.19),(-.89,.12)],.36,m,.026)
    cylinder("Trunnion",(0,0,0),.25,.53,m,F)
    cylinder("Pivot nut",(0,-.30,0),.14,.08,m,F,8)
    cylinder("Seat swivel",(-.68,0,-.16),.085,.42,m,F)
    for z,r,d in [(0,.36,.86),(.43,.39,.13),(-.43,.39,.13),(-.55,.29,.11)]:
        cylinder("Mallet",(1.63,0,z),r,d,m,sides=10,bevel=.024)
    for x in (1.14,1.24):
        box("Ferrule",(x,0,0),(.072,.41,.34),m)


def stand(p):
    from core.ironwork import cylinder, box, bar
    m=p.iron
    box("Foundation",(0,.19,-1.28),(3.28,1.31,.19),m,.044)
    box("Anvil foot",(1.08,0,-1.10),(.86,.83,.18),m,.03)
    box("Waist",(1.08,0,-.87),(.49,.53,.32),m,.035)
    box("Anvil",(1.08,0,-.6575),(.85,.76,.105),m,.018)
    for x in (-.88,-.39):
        bar("A frame",(x,.76,-1.2),(-.55,.76,0),.17,.23,m,.02)
    cylinder("Journal",(-.55,.584,0),.25,.58,m,F)
    cylinder("Pin",(-.55,.28,0),.11,.03,m,F)
    cylinder("Spring stool",(-1.059,0,-1.1575),.29,.065,m)
    anchor(p,.26,-.18485)


def mallet():
    def cap(p):
        from core.ironwork import cylinder
        cylinder("Spring pan",(0,0,-.117),.26,.064,p.iron)
    seat=Part("Swivel",cap,{"pin":Socket("pin",axis=F),"pan":Socket("spring",(0,0,-.149))})
    arm=Part("Swing",helve,{"eye":Socket("pin",axis=F),
             "seat":Socket("pin",(-.68,0,-.16),F)},(Joint("seat",seat,"pin",roll=-ANGLE),))
    bearing,joint=drive((.26,.48,-.18485))
    return Part("Helve",stand,{"drive":bearing,"pivot":Socket("pin",(-.55,0,0),F),
                "foot":Socket("spring",(-1.04,0,-1.125))},
                (joint,Joint("pivot",arm,"eye",roll=ANGLE)),
                (Spring(("foot",),("pivot","seat","pan"),.37,.067,4,1,.48,"satin"),))


STUDIES={"forge-stamp":linear(),"forge-ram":linear(side=True),
         "forge-cylinder":linear(housed=True),"forge-helve":mallet()}
