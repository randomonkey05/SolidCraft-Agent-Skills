# Sketch ids and dimensions

Part of the `solidcraft-modeling` reference, split out of `reference.md` to be read on demand.

## Ids

- **Numbering:** every creator returns `created: {points, curves, constraints, dimensions}`. Ids are stable and numbered per sketch.
- **Curves:** `l1`, `c1`, `a1`.
- **Points:** `p1`, `l1.start`, `l1.end`, `c1.center`, `a1.center`, and the sketch origin `"origin"`.
- **Rectangles:** `sketch.rectangle.*` also returns `sides {bottom,right,top,left}` and `corners {bottom_left,...}`.
  - `sketch.rectangle.two_point`, `sketch.rectangle.center`, `sketch.rectangle.three_point` and `sketch.rectangle.rounded` accept `equal: true` (default false). This creates a square with an Equal constraint between adjacent straight sides. Two-point and rounded squares use the larger cursor extent; center squares use twice the larger center-to-corner offset. Three-point squares keep the first edge and choose the perpendicular side from the third point. For example, `{p0:[0,0],p1:[20,10],equal:true}` draws a 20 × 20 two-point square. Rounded squares apply the radius after squaring. Referenced points and expression coordinates remain constrained.
  - Two-point and center rectangles accept `rotatable: true` independently of `equal`, keeping one Horizontal constraint on the bottom side. Set both to keep the sides equal, then delete that Horizontal constraint to let the square turn.
  - `rectangle.center` adds 2 construction diagonals, so each corner joins 3 lines. With `center` and `corner` given as coordinates its centre point is `p5` (the fifth point it makes).
  - `rectangle.two_point` (`p0`, `p1`) and `rectangle.center` (`center`, `corner`) also take a snap that holds the point: `"mid:<line>"`, `"on:<curve>:x,y"`, `"x:<a>+<b>:x,y"`, `"vertex:x,y,z"`, `{vertex: [x,y,z]}` or `{on_edge: [x,y,z]}`. The snap's point is made before the rectangle's own, so do not count ids then: read the corners from `corners` and all new points from `created.points`. A `center` snapped onto a curve, a midpoint or a crossing is the first point in `created.points`.
  - `sketch.fillet {point}` on its corners works on 0.77 (construction lines are left out); on 0.57 use `{a:"l1", b:"l4", radius}` or the 3D `solid.fillet`.
- **Slots:** `sketch.slot.overall` and `sketch.slot.center_to_center` create 2 lines, 2 arcs and 4 points, plus `a1.center` and `a2.center`. The ids count on from what the sketch already has: in an empty sketch `l1, a1, l2, a2` and `p1`-`p4`, after a `rectangle.two_point` `l5, a1, l6, a2` and `p5`-`p8`. On 0.77 a slot also makes a construction centre line (`l3`, the reply's `centre_line`) and its middle point (`p5`, `middle`), so later ids shift by one: read `created`. The first arc (`a1`) is the round end at `p1`, the second the one at `p0`.
  - The `length` role of `slot.overall` is the overall length. The arc centres are at ±(length/2 - width/2).
  - After `length` and `width`, 3 dof remain. To remove them, dimension `origin` to `a1.center` horizontally and vertically, and `origin` to `a2.center` vertically. For a slot along Y the solver refuses that last dimension as over-constraining; dimension `a2.center` horizontally instead.
  - `sketch.slot.center_point` creates no centre point. Dimension an arc centre instead.
- **Circles:** `sketch.circle.center` creates `c1` and `c1.center`, and no `p` point.
- **Dimensions** share the `k` counter with constraints.
- **Constraints can add curves:** a constraint about an axis, such as `sketch.constraint.symmetry` with `line:"y"`, adds a construction line and so takes the next `l` id. Read `created` before you count further.
- **Symmetry of two lines:** pass `mode:"lines"` to mirror the lines while letting their endpoints slide. Pass `mode:"endpoints"` or omit `mode` to mirror the endpoints in pairs.
- **Over-constraining** is refused with `that conflicts with the sketch: neither entity can move to satisfy it`. For example, symmetry already makes two circles equal.

## Dimensions

```json
{"command":"sketch.dimension","params":{"entities":["origin","c1.center"],"type":"horizontal","value":"w/2 - wall - 6"}}
{"command":"sketch.dimension","params":{"entities":["c1"],"type":"diameter","value":"6"}}
{"command":"sketch.dimension","params":{"entities":["l1"],"value":"w"}}
{"command":"sketch.dimension","params":{"entities":["l1","c1"],"value":"2"}}
{"command":"sketch.dimension","params":{"entities":["c1","c2"],"value":"3"}}
```

A line, a point or another circle with a circle or arc measures to its edge (0 is tangent, or the point on the circle); two circles measure between their edges (the overlap when they cross, the thinnest wall when one is inside the other). Give the centre point (`c1.center`) for the distance to the centre.

Distances are unsigned. Draw the geometry on the correct side first, and the dimension keeps it there.

`sketch.draw.dimensioned` creates a shape and its dimensions in one undo step. The dimension roles depend on the creator:

| Creator | Roles |
|---|---|
| `line` (exactly 2 points) | `length`, `angle` |
| `rectangle.*` | `width`, `height` |
| `circle.*` | `radius` or `diameter` |
| `arc.center_point` | `radius`, `sweep` |
| `slot.center_to_center`, `slot.overall` | `length`, `width` |
| `polygon.*` | `radius` |

```json
{"command":"sketch.draw.dimensioned","params":{"command":"sketch.rectangle.center","params":{"center":[0,0],"corner":[35,25]},"dimensions":{"width":"w","height":"d"}}}
```
