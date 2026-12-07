# Sanity table and gate result

Part of `solidcraft-requirements-and-sanity`, read when a no-reference design is about to be called finished. Claim labels (Verified, Inferred, Unverified) live in `solidcraft-delivery-gate`.

## Sanity table
Before calling a no-reference design finished, fill the rows that apply. Each row gets a number with a unit, or the word `unknown`.

| Check | Evidence |
|---|---|
| Function and load path | where force enters, where it leaves |
| Interfaces | dimensioned, not only drawn |
| Material and process | and the limits that follow (see `solidcraft-3d-print-dfm`, `solidcraft-sheet-metal`, `solidcraft-sheet-metal-flatpack`, `solidcraft-dfm-review`; the delivery gate lists every process skill in one table) |
| Minimum wall or section | measured value vs the process minimum |
| Hole edge and hole-to-hole distance | smallest value in the part, vs the starting values in `solidcraft-hole-fastener-rules` |
| Clearances and fits | shaft, bearing, fastener, tool and assembly access |
| Standard parts | fastener sizes, clearance holes, counterbores, stock thicknesses |
| Interference | checked (assembly or motion) or explicitly unverified |
| Failure modes | bending, shear, pull-out, buckling, wear, loosening |

Do not invent process numbers: take them from the process skills above, from `solidcraft-hole-fastener-rules` or from the user's data. Ribs, fillets and holes added for looks are not a load path.

## Gate result
- **Pass**: every applicable row has a number or an honest `unknown`, and no claim is stronger than its evidence.
- **Partial**: some rows unknown; say which and what would close them.
- **Fail**: no interfaces, no load path on a structural part, or an unquantified minimum wall.

A good-looking model does not compensate for a failed row. Report the gate result next to the screenshot.
