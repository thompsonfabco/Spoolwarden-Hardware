# Rev B fabrication candidate - not released

These files are generated from the included Rev B KiCad project after its digital checks. They are engineering prototype inputs, not an instruction to place an order. Module/socket geometry, cable mating and mapping, mechanical exclusion, current/thermal behavior and the remaining final qualification cases are unverified.

Target: 89 x 52 mm; two copper layers; 1.6 mm nominal finished thickness; 2 oz outer copper. Confirm fabricator tolerances, the final stackup, actual selected parts and the permitted assembly process before release. R27/R28/R40-R43 remain DNP. The fuse's specified assembly-temperature limits require a compatible process. Position files contain only fitted references; the SMD file additionally omits through-hole parts. U1 procurement is one module plus two sockets, not a bare IC. The two paste Gerbers are an explicit DNP-excluded assembly variant, exported from a temporary copy with paste layers removed only from omitted-part pads. The native PCB and copper Gerbers retain those pads. The paste-DNP report confirms all six omitted references have no stencil openings.

The board-only STEP intentionally omits unqualified module and connector body geometry. Review the separate parameterized mechanical assembly and its assumptions before treating any solid model as a fit reference.
