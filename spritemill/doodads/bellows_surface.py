"""Rest and pressure-deformed chamber geometry for standalone bellows."""
from math import sin, cos, tau, pi, radians
from doodads import horizontal_bellows as hb


def perimeter(r, bow):
    # Each quadrant has a bowed panel and a small quarter-round at its end.
    row = []
    corner = .015
    for side in range(4):
        for i in range(30):
            if i < 24:
                s = 2*i/24-1
                y,z = (r-corner)*s, -r-bow*(1-s*s)
            else:
                a = (i-24)*pi/12
                y,z = r-corner+corner*sin(a), -r+corner-corner*cos(a)
            for _ in range(side):
                y,z = -z,y
            row.append((y,z))
    return row


def linear(square, amount, pressure):
    # Quadratic fillets around crests and valleys keep topology fixed at reversals.
    controls = []
    for j, ring in enumerate(hb.linear_rows(True,amount)):
        x,r,_ = ring[2]
        bow = .044*pressure*sin(pi*j/8) if 0<j<8 else 0
        controls.append((x,r,bow))
    profile = [controls[0]]
    for j in range(1,8):
        for i in range(7):
            t = i/6
            u,v = .125*(1-t)**2, .125*t*t
            profile.append(tuple(u*a+(1-u-v)*b+v*c for a,b,c in
                                 zip(*controls[j-1:j+2])))
    profile.append(controls[-1])
    for x,r,bow in profile:
        if square:
            yield [(x,y,z) for y,z in perimeter(r,bow)]
        else:
            yield [(x,(r+bow)*cos(tau*i/96),(r+bow)*sin(tau*i/96)) for i in range(96)]


def fan(amount, pressure):
    # Bow the long flanks between throat and heel, tapering to both board seams.
    rings = hb.hinged(amount, rows_only=True)
    for j,ring in enumerate(rings):
        bow = .044*pressure*sin(pi*j/(len(rings)-1))
        row = []
        for i,(x,y,z) in enumerate(ring):
            if i in (0,len(ring)-2):
                x1,y1,z1 = ring[i+1]
                for k in range(16):
                    t = k/16
                    s = t if i==0 else 1-t
                    dy = bow*(s+.65*sin(pi*s))
                    row.append((x+t*(x1-x),y+t*(y1-y)+(-dy if i==0 else dy),z+t*(z1-z)))
            else:
                if i==len(ring)-1:
                    row.append((x,y,z))
                    continue
                a = (i-19)*pi/32
                b = radians(35-25*amount)*j/48
                dx = bow*max(0,cos(a))
                row.append((x+dx*cos(b),y+bow*sin(a),z+dx*sin(b)))
        yield row


def surface(kind, amount, pressure):
    return list(fan(amount,pressure) if kind=="hinged" else linear(kind=="square",amount,pressure))
