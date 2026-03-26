#!/usr/bin/python3

import sys, math
from dataclasses import dataclass
import svg

with open(sys.argv[1], 'r') as f:
    lx = map(str.strip, f.readlines())


@dataclass
class Point:
    x : int
    y : int
    

@dataclass
class Circle:
    mid  : Point
    rad  : Point

    def radius(self):
        return math.sqrt(
            (self.mid.x - self.rad.x) ** 2 + 
            (self.mid.y - self.rad.y) ** 2
        )

@dataclass
class Line:
    fst  : Point
    snd  : Point


points = {
    'origin' : Point(x=0, y=0),
    'unit'   : Point(x=1, y=0),
    'tinu'   : Point(x=0, y=1),
}

constructs = {
}



def circle_circle_intersect(alpha, beta):
    x0 = alpha.mid.x
    y0 = alpha.mid.y
    r0 = alpha.radius()
    x1 = beta.mid.x
    y1 = beta.mid.y
    r1 = beta.radius()

    dx = x1 - x0
    dy = y1 - y0

    #check if intersect
    mid_dist = math.sqrt(dx ** 2 + dy ** 2)
    rad_dist = r0 + r1
    if mid_dist > rad_dist:
        print(f"Intersection does not exist because circles do not touch.")
        sys.exit(1)

    a = (r0**2-r1**2+mid_dist**2)/(2*mid_dist)
    h = math.sqrt(r0 ** 2 - a ** 2)
    x2 = x0 + a*dx/mid_dist
    y2 = y0 + a*dy/mid_dist

    x3 = x2 + h*dy/mid_dist
    y3 = y2 - h*dx/mid_dist

    x4 = x2 - h*dy/mid_dist
    y4 = y2 + h*dx/mid_dist

    return Point(x3, y3), Point(x4, y4)

def line_line_intersect(alpha, beta):
    
    xdiff = Point(alpha.fst.x - alpha.snd.x, beta.fst.x - beta.snd.x)
    ydiff = Point(alpha.fst.y - alpha.snd.y, beta.fst.y - beta.snd.y)

    def det(a, b):
        return a.x * b.y - a.y * b.x

    div = det(xdiff, ydiff)
    if div == 0:
        print(f"Intersection does not exist because lines are parallel.")
        sys.exit(1)

    d = Point(det(alpha.fst, alpha.snd), det(beta.fst, beta.snd))
    x = det(d, xdiff) / div
    y = det(d, ydiff) / div
    return Point(x, y)


def circle_line_intersect(circle, line):
    #first figure out the point on the line closest to the circle midpoint.
    # for this, first translate the fst point to the origin and then
    # perform a basis swap on the second point, which that they for
    # a perpendicular bisector of the original line.
    # then retransform the fst point to the mid point of the circle.
    # the new and the old line will intersect at the point on the first
    # line closes to the midpoint. QED
    x_prime = (line.snd.y - line.fst.y) + circle.mid.x
    y_prime = (line.snd.x - line.fst.x) + circle.mid.y
    intersectant = Line(Point(x_prime, y_prime), circle.mid)

    projected = line_line_intersect(line, intersectant)

    #the project point is half-way between the two intersection points,
    # of the line and the circle. the distance can be computed
    # if the radius and the distance to the midpoint are known likewise.
    dist_proj_mid = math.sqrt(
        (projected.x - circle.mid.x) ** 2 +
        (projected.y - circle.mid.y) ** 2
    )

    dist_proj_inter = math.sqrt(dist_proj_mid ** 2 + circle.radius() ** 2)

    #compute direction vector
    vec_x = line.fst.x - line.snd.x
    vec_y = line.fst.y - line.snd.y
    length = math.sqrt(vec_x**2 + vec_y**2)
    dir_x = vec_x / length
    dir_y = vec_y / length

    return (
        Point(dir_x *  dist_proj_inter + projected.x, dir_y *  dist_proj_inter + projected.y),
        Point(dir_x * -dist_proj_inter + projected.x, dir_y * -dist_proj_inter + projected.y)
    )




#elements to render
show = list()

for l in lx:
    if not l.strip(): continue
    if l.startswith('#'): continue
    name_raw, tail = ([None] if ':' not in l else []) + l.split(':', 1)
    terms = list(filter(lambda x: len(x) > 0, tail.split(' ')))

    name = name_raw.strip('-')

    print(f">>>: {name}")

    match terms:
        case 'circle', mid, rad:
            obj = Circle(points[mid], points[rad])
            constructs[name] = obj
        case 'line', fst, snd:
            obj = Line(points[fst], points[snd])
            constructs[name] = obj
        case 'inter', polarity, alpha_name, beta_name:
            alpha = constructs[alpha_name]
            beta  = constructs[beta_name]

            if type(alpha) is Circle and type(beta) is Circle:
                p1, p2 = circle_circle_intersect(alpha, beta)

            if type(alpha) is Circle and type(beta) is Line:
                p1, p2 = circle_line_intersect(circle=alpha, line=beta)

            if type(alpha) is Line and type(beta) is Circle:
                p1, p2 = circle_line_intersect(circle=beta, line=alpha)

            if type(alpha) is Line and type(beta) is Line:
                p1 = line_line_intersect(alpha, beta)
                p2 = p1
                
                  
            match polarity:
                case 'yin':  obj = p1
                case 'yang': obj = p2
                case x:
                    print(f"Polarity '{x}' of intersect is neither yin nor yang.")
                    sys.exit(1)

            points[name] = obj

    if not name_raw.startswith('-'):
        show.append(obj)

                    

elements = [] 
for con in show:
    if type(con) is Circle:
        elements.append(svg.Circle(
            cx = con.mid.x,
            cy = con.mid.y,
            r  = con.radius(),
            stroke='black',
            fill='none',
            stroke_width='0.1%'
        ))

    if type(con) is Line:
        elements.append(svg.Line(
            x1 = con.fst.x,
            x2 = con.snd.x,
            y1 = con.fst.y,
            y2 = con.snd.y,
            stroke='black',
            stroke_width='0.1%'
        ))

    if type(con) is Point:
        elements.append(svg.Circle(
            cx = con.x,
            cy = con.y,
            r  = 0.05,
            stroke='none',
            fill  ='red',
        ))
   
canvas = svg.SVG(width=1000, height=1000, elements=elements, viewBox=svg.ViewBoxSpec(-5, -5, 10, 10))
with open('build.svg', 'w') as f:
    f.write(str(canvas))
    

print(constructs)
print(points)


