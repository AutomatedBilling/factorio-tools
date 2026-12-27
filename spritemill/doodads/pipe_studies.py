"""Untextured route comparisons and simple host fixtures."""
from math import cos, sin, tau
from . import Part
from functools import partial
from .pipes import DEFAULT_FINISH, pipe_run


def study(name, routes, fixture=None):
    def build(p):
        from core import ironwork as iw
        for route in routes:
            route.part.build(p)
        def plate(at, size):
            iw.box("Housing",at,size,p.iron,.026)
        if fixture == "return":
            plate((0,.37,0),(1.13,.24,.42))
        if fixture == "offset":
            plate((.23,0,-.235),(.68,.4,.47))
            plate((.23,0,.01),(.73,.45,.06))
        if fixture == "riser":
            plate((0,.24,0),(.63,.15,1.42))
            for z in (-.34,.34):
                iw.box("Foot",(0,.145,z),(.38,.05,.16),p.iron)
                iw.box("Standoff",(0,.106,z),(.1,.062,.09),p.iron)
                iw.ring("Clamp",(0,0,z),.095,.065,.092,p.iron)
                for x in (-.14,.14):
                    iw.cylinder("Stud",(x,.11,z),.029,.04,p.iron,iw.FRONT,6,.003)
        if fixture == "wrap":
            plate((0,.06,0),(.8,.65,.75))
        if fixture == "boiler":
            plate((0,.22,0),(2.08,.44,1.46))
            for z in (-.68,.68):
                plate((0,.21,z),(2.17,.5,.105))
            for y,r,h in [(-.05,.44,.1),(-.115,.37,.07),(-.165,.29,.06),(-.21,.09,.06)]:
                iw.cylinder("Hatch",(0,y,0),r,h,p.iron,iw.FRONT,48,.014)
            for i in range(12):
                t = tau*i/12
                iw.cylinder("Dog",(.402*cos(t),-.118,.402*sin(t)),.031,.048,p.iron,iw.FRONT,6,.004)
            iw.bar("Latch",(-.18,-.25,0),(.18,-.25,0),.05,.05,p.iron)
    return Part(name,build,{})


def studies(finish=DEFAULT_FINISH):
    route = partial(pipe_run, finish=finish)

    def loop(name, path, segment, radius=.065):
        return route(name,path,start="flange",end="flange",radius=radius,
                        unions=[dict(segment=segment,fraction=.5)])

    return {
        "pipe-return":study("Return",[loop("Return",[(-.325,.25,0),(-.325,-.53,0),
                                                    (.325,-.53,0),(.325,.25,0)],1)],"return"),
        "pipe-elbows":study("Cast and swept",[
            route(style,[(x-.51,0,-.29),(x,0,-.29),(x,0,.34)],elbow=style,
                     start="flange",end="flange") for x,style in [(-.17,"cast"),(.67,"swept")]]),
        "pipe-offset":study("Offset",[route("Bypass",[(-.93,0,-.22),(-.57,0,-.22),
                            (-.12,0,.23),(.93,0,.23)],start="flange",end="flange")],"offset"),
        "pipe-riser":study("Riser",[route("Lift",[(0,0,-.8),(0,0,.8)],
                           unions=[dict(segment=0,fraction=.5)],start="flange",end="flange")],"riser"),
        "pipe-wrap":study("Wrap",[route("Wrap",[(-.4,.16,-.19),(-.69,.16,-.19),
                         (-.69,-.5,-.19),(.62,-.5,-.19),(.62,-.5,.76),(.62,.06,.76),(.14,.06,.76),(.14,.06,.375)],
                         start="flange",end="flange")],"wrap"),
        "pipe-boiler":study("Boiler",[loop("Side",[(s*.72,0,-.44),(s*.72,-.41,-.44),
                          (s*.72,-.41,.44),(s*.72,0,.44)],1,.078) for s in (-1,1)],"boiler"),
    }


STUDIES = studies()
