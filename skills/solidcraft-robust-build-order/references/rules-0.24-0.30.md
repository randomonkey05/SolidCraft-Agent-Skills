# Build-order rules from SolidCraft 0.24-0.30 (history)

Part of `solidcraft-robust-build-order`, read on demand. These workarounds were needed before the solidcore kernel (0.40). Retested on 0.53 and not needed there (spot-checked on 0.57). Read when a step really fails on a current release, or when working on an old release.

- **Late intersect:** on 0.24-0.30 an intersect after a bore once returned a silently wrong solid (centre of mass shifted, volume +60%) with no error. On 0.53 the same order gave the right volume. Intersecting late? Check the volume.
- **Coincident cylinders:** a tool surface coincident or tangent with a cylindrical face of the target failed. Offset the tool radius by +1 mm (R+0.3 failed with `boolean Cut: no result`).
- **Coplanar tool faces:** a tool face coplanar with an existing face (a cut starting exactly on a wall an earlier cut opened) could hang the app. Start the tool 0.5-1 mm inside empty space and lengthen the distance. Sheet-metal tools coplanar with a sheet face were not retested: keep the margin there.
- **Fillets on complex bodies, one group per call:** one `solid.fillet` call per small group (for example 4 picks) with `fit:"reduce"`. Never several fillets in one batch: a device call times out at about 60 s, fillets on a body with a sphere took 35-100 s, and 6 edges at once ran for more than 20 minutes. On 0.53, 3 fillet features in one batch took 5.4 s and a base R2 no longer needs `fit: reduce`.
- **Fillet order:** the vertical edge first, then the horizontal ones (`blend ending in an earlier round`).
