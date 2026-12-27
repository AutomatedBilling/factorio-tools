"""Clay studies. Radii are measured at the pitch circle (heel for bevels)."""
from functools import partial
from math import gcd, cos, sin, pi, tau, hypot, isfinite, isclose

from . import Part, Joint, Socket, Spin

FRONT = (0, -1, 0)
BACK = (0, 1, 0)
DOWN = (0, 0, -1)
SPOKES = 6


# Fraction of a circular pitch, height in modules. Short, relieved teeth.
PROFILE = ((-.34, -1), (-.22, 0), (-.125, .76),
           (.125, .76), (.22, 0), (.34, -1))


def pitch(r, n):
    if not isfinite(r) or r <= 0 or type(n) is not int or n < 12:
        raise ValueError("Use a positive pitch radius and at least 12 whole teeth")
    return 2*r/n


def wheel(r, n, cone, width, unit, p):
    from core.ironwork import band_mesh, mesh, cylinder, ring, rod, extrude
    m = pitch(r, n)
    metal = p.sand_cast
    # Sweep a rim with an open bore. Both pitch radii shrink toward
    # the common apex. Tooth height follows the pitch cone normal.
    distance = hypot(r, cone)
    face = width/distance
    depth = width/2
    sections = []
    # Keep the rim near the tooth roots as the wheel grows.
    bore = min((.84 if cone else .87)*r,
               (1-face)*r - 1.55*m if cone else r-2.4*m)
    spoke = min(.082*(r*unit)**.5, .39*width, .14*unit)
    for i in range(n):
        for f, h in PROFILE:
            a = tau*(i+f)/n
            def point(radius, z):
                return (radius*cos(a), radius*sin(a), z)
            if cone:
                radius = r + h*m*cone/distance
                z = -h*m*r/distance
                toe = (1-face)*(cone+z)-cone
                # Terminate the tooth at the toe. A circular shoulder keeps
                # the tooth grooves from spreading across the entire web.
                shoulder = (1-face)*(r-1.18*m*cone/distance)
                floor = (1-face)*1.18*m*r/distance-face*cone
                section = [point(bore, min(-.09*unit, floor)),
                           point(shoulder, floor), point((1-face)*radius, toe),
                           point(radius, z), point(r-1.18*m*cone/distance, .23*unit),
                           point(bore, .23*unit)]
            else:
                section = [point(bore, -depth), point(r+h*m, -depth),
                           point(r+h*m, depth), point(bore, depth)]
            sections.append(section)
    rim = mesh("Toothed rim", *band_mesh(sections), metal, (0, 0, 0), .044*m, p.honed)
    # The working strip runs from toe to heel on bevels and back to
    # front on spurs. Leave the root lands and wheel web as cast.
    stride = len(sections[0])
    strip = 2 if cone else 1
    for poly in rim.data.polygons:
        if (poly.index % stride == strip and
                poly.index // stride % len(PROFILE) != len(PROFILE)-1):
            poly.material_index = 1
    # Long arms can grow wider in the wheel plane without making
    # the tooth faces or the bearing journals any deeper.
    long_arm = bore > 2*unit
    hub = max(.245*unit, .085*r) if long_arm else .245*unit
    end = bore + .045*unit
    for i in range(SPOKES):
        a = tau*i/SPOKES
        if long_arm:
            outline = [(.78*hub, -.49*hub), (.33*bore, -.38*hub),
                       (.90*bore, -.29*hub), (end, -.45*hub)]
            outline += [(x, -y) for x, y in reversed(outline)]
            extrude("Spoke", (0, 0, 0),
                    [(x*cos(a)-y*sin(a), x*sin(a)+y*cos(a)) for x,y in outline],
                    1.55*spoke, metal, .20*spoke, axis=(0, 0, 1))
        else:
            rod("Spoke", (.16*unit*cos(a), .16*unit*sin(a), 0),
                (end*cos(a), end*sin(a), 0), spoke, metal)
    if not cone:
        ring("Raised lip", (0, 0, depth), bore+.07*unit, bore, .045*unit, p.honed)
    cylinder("Boss", (0, 0, 0), hub, .46*unit, metal)
    cylinder("Axle", (0, 0, .28*unit if cone else -.28*unit),
             .115*unit, 1.27*unit, p.honed)
    cylinder("Key nut", (0, 0, (-.255 if cone else .255)*unit),
             .166*unit, .10*unit, p.honed, sides=6)


def rotor(r, n, cone, width, unit):
    return Part("Bevel" if cone else "Spur", partial(wheel, r, n, cone, width, unit),
                {"hub": Socket("shaft")})


def bearing(p, at, axis, r):
    from core.ironwork import ring
    ring("Journal", at, .28*r, .123*r, .45*r, p.sand_cast, axis)
    ring("Bearing band", at, .31*r, .27*r, .17*r, p.honed, axis)


def trestle(seats, floor, p):
    from core.ironwork import box
    for x, r in seats:
        y = .57*r
        post = max(.34*r, -.065*floor)
        bearing(p, (x, y, 0), FRONT, r)
        box("Pillar", (x, y, (floor-.20*r)/2),
            (post, .32*r, -floor-.20*r), p.seam_finishes[0])
        box("Shoe", (x, y, floor), (max(.72*r, 1.6*post), .62*r, .16*r), p.seam_finishes[0])


def elbow(radius_a, radius_b, a, b, p):
    from core.ironwork import box
    y = radius_a+.57*b
    z = -radius_b-.57*a
    bearing(p, (0, y, 0), BACK, b)
    bearing(p, (0, 0, z), DOWN, a)
    box("Heel post", (0, y, (z-.2*b)/2), (.38*b, .33*b, -z-.2*b), p.seam_finishes[0])
    box("Bridge", (0, (y+.2*a)/2, z), (.40*a, y-.2*a, .30*a), p.seam_finishes[0])
    box("Foot", (0, y, z), (.85*b, .61*b, .38*a), p.seam_finishes[0])


def gear_pair(radius_a, radius_b, teeth_a, teeth_b, mesh_mode, *, face_width=None):
    """Shared face width in tiles, measured axially for spurs and along the bevel cone."""
    a, b, na, nb = radius_a, radius_b, teeth_a, teeth_b
    m = pitch(a, na)
    if not isclose(m, pitch(b, nb)):
        raise ValueError("Pitch radii and tooth counts must share the same ratio")
    small = min(a, b)
    width = min(2.5*m, .36*small) if face_width is None else face_width
    if not isfinite(width) or not 0 < width <= .5*small:
        raise ValueError("Face width must be positive and at most half the smaller pitch radius")
    # Size the shaft and its bearing together. Allow a modest increase
    # for long spokes without scaling every fitting by the gear ratio.
    base = min(small, 2.2*width + 2*m)
    u, v = (min(r, base*(r/small)**.23) for r in (a, b))
    if mesh_mode == "coplanar":
        seats = ((-b, u), (a, v))
        build = partial(trestle, seats, -max(a,b)-1.5*m)
        axes = [Socket("shaft", (x, 0, 0), FRONT) for x, r in seats]
        cones = (0, 0)
        rolls = (0, pi+pi/nb)
    elif mesh_mode == "bevel":
        if max(a,b) > 10*min(a,b) + 1e-12:
            raise ValueError("This bevel housing supports ratios up to 10:1")
        build = partial(elbow, a, b, u, v)
        axes = [Socket("shaft", (0, 0, -b), DOWN), Socket("shaft", (0, a, 0), BACK)]
        cones = (b, a)
        rolls = (-pi/2, pi/2+pi/nb)
    else:
        raise ValueError("Choose coplanar or bevel")
    # Smallest complete loop that returns both textured wheels to rest.
    divisor = gcd(na, nb)
    return Part("Gear pair", build, {"mount": Socket("base"), "input": axes[0],
                                    "output": axes[1]}, (
        Joint("input", rotor(a, na, cones[0], width, u), "hub", Spin(nb//divisor), roll=rolls[0]),
        Joint("output", rotor(b, nb, cones[1], width, v), "hub", Spin(-na//divisor), roll=rolls[1])))


def corner_study(a, b, na, nb, width, roll=.64):
    pair = gear_pair(a, b, na, nb, "bevel", face_width=width)
    return Part("Corner study", None, {"base": Socket("base")},
                (Joint("base", pair, "mount", roll=roll),))


STUDIES = {
    "gear-flat": gear_pair(1, .50, 24, 12, "coplanar", face_width=.20),
    "gear-corner": corner_study(1, .50, 24, 12, .20),
    "gear-flat-equal": gear_pair(.75, .75, 16, 16, "coplanar", face_width=.24),
    "gear-corner-equal": corner_study(.75, .75, 16, 16, .24),
    "gear-flat-ten": gear_pair(2.70, .27, 120, 12, "coplanar", face_width=.135),
    "gear-corner-ten": corner_study(2.70, .27, 120, 12, .135, roll=3.73),
}
