# Euclidean Engine

For millennia, people have done Euclidean construction by hand.
But now, an invention the likes of which can rival even the Transmutation Engine,
in magnitude: I made a computer do it with shitty math.


You feed in a text file (examples can be found under `prg/`) containing
a construction labeled by the name of the resulting objects:
```
<name> : circle <origin> <radiant>
<name> : line <first> <second>
<name> : inter (yin | yang) <first> <second>
```
The `circle` directive constructs a circle at the point `<origin>`
going through the point `<radiant>`. The `line` directive
constructs a line through the points `<first>` and `<second>`.
And last but not least, the `inter` directive intersects
the `<first>` and `<second>` elements to produce a point.
Intersection of some elements produces two points.
This is disambiguated by the `yin` / `yang` parameter.
(To find the right one, just try it lol. The logic to 
yin and yang is too difficult to remember.
It just needs to be consistent, which it it.)
The name of a construction may be prefixed with a dash `-`
to prevent the element from being rendered. The name itself
is not changed by this. This, for example, is the way this
is realized:
```
-<name> : ...
          ... line <name> ...
```

There are three built-in points:
- `origin` which is the universe origin. (x=0,y=0)
- `unit` defines the unit. (x=1,y=0)
- `tinu` defined a point which can form the
    perpendicular bisector with the origin to the unit.
    it is entirely optional as it may be trivially constructed. (x=0,y=1)
Those built-in point are never rendered, as they have no
name which could be `-`-prefixed to prevent them from being rendered.


DISCLAIMER: The intersection computation math might be really really buggy.

