# Rev B guard and C3 retainer CAD

**Editable engineering CAD is included. Physical qualification and manufacturing release remain pending.** These files implement a candidate captive guard and a captured C3 retainer. They are not the older integrated-module design, and they do not claim that an unmeasured Bambu cable or Super Mini clone has been proven safe.

## Files and rebuilding

- `build_guard.py` and `parameters.json`: editable CadQuery model and dimensional inputs.
- `guard-fixed-rear.step/.stl`: rear escutcheon, side guides, hard end stops, front-M2 mounting arms and retainer supports.
- `guard-fixed-front.step/.stl`: fixed front panel, three port tunnels, captive-knob slot and retainer-head pockets.
- `guard-slider.step/.stl`: translating mask, three offset windows, captive thumb knob and retainer key slots.
- `c3-retainer.step/.stl`: bridge and edge fingers that limit module lift, with two mechanically captured T-keys.
- `guard-assembly-bus.step`: named assembly in BUS, with explicitly named PCB/module/socket/header reference shapes.
- `assembly-bus.svg`, `assembly-service.svg`: hidden-line projections from the actual CAD solids.
- `mechanical-review.png`: colored BUS, SERVICE and exploded views of those solids.
- `cad-checks.json`: actual solid-validity, intersection and nominal cross-section checks.
- `render_review.py`: reproducible surface renderer for the review views.

Use Python with **CadQuery 2.7.0**; the colored review also uses Matplotlib. From this directory:

```sh
python build_guard.py
python render_review.py
```

The source is the editable design. STEP files provide neutral CAD exchange; STLs are candidate prototype meshes, not qualified print releases. Preserve the paired parameters and code: principal dimensions are in JSON, while some local fastener/support details remain named construction dimensions in the Python source. A change to the connector stack or frame layout may require coordinated edits and regeneration, not only changing one number.

## Coordinate and geometry contract

The PCB is **89 × 52 × 1.6 mm**, with top surface Z = 0, front edge Y = 0 and mating toward -Y. Its six mounting holes match the standard. The guard uses the **front two M2 holes**, (5.375, 8.25) and (83.625, 8.25), leaving both M3 holes and the rear M2 holes available.

The fixed guard is **92 mm wide and 63 mm high**, spanning X = -1.5..90.5 and Z = -23..40. It extends 1.5 mm beyond each board side to give the front-cover fasteners adequate surrounding material. The thumb knob reaches Y = -15. These are the candidate fixture dimensions, not an existing-enclosure fit claim.

| Parameter | Current construction value | Evidence/status |
|---|---:|---|
| J1 / USB / J2 X axes | 20 / 44.5 / 69 mm | Selected packet placement |
| U1 socket origin | (36.88, 2.37), 0° | Candidate PCB placement; nominal module body starts at Y = 0 |
| J1/J2 pad-1 positions | (17, 8.92) / (66, 8.92), 0° | Candidate stock-footprint placement; nominal front face Y = 0 |
| Bus aperture axis Z | 5.0 mm | **Unmeasured construction default**; not a dimension read from the manufacturer drawing |
| Female socket height | 8.5 mm | **Unmeasured construction default** |
| Male-header spacer | 2.5 mm | **Unmeasured construction default** |
| Module PCB bottom/top | 11.0 / 12.0 mm | Derived from those defaults and a 1.0 mm module PCB |
| USB aperture axis Z | 13.5 mm | **Unmeasured construction default** |
| Module lift gap under retainer fingers | 0.2 mm | Nominal construction clearance, with no force/tolerance qualification |
| Bus windows | 14 × 14 mm | Packet candidate aperture size |
| USB window | 16 × 10 mm | Packet candidate aperture size |
| Slider travel | 16 mm in Z | Packet candidate travel |
| Mask Y interval | -6.7..-4.3 mm | Candidate blocking region; real first-contact/last-break depths remain unknown |

The underside mounting arms occupy X = 1.375..9.375 and 79.625..87.625, Y = 0..12.25 and Z = -6..-3.2. Their Ø5 mm standoffs rise to the PCB underside at Z = -1.6. No lead tail may collide with those volumes.

The retainer support arms occupy X = 29..34 and 55..60, Y = -1.1..15.5 and Z = 9.5..12.5. The bridge is higher; its two fingers reach down only over the nominal module board edges. Check actual edge components, socket seating, button access and antenna clearance against the selected module. The model does not substitute a generic PCB box for a measured module assembly.

## Captive states and disassembly

The mask has two operating positions and one **neutral assembly position**:

| Position | Nominal port state | Retainer/front-cover behavior |
|---|---|---|
| BUS, q = 0 | Both Bambu ports open; USB covered | T-heads and the thumb head cannot pass their release windows |
| Neutral, q = 8 mm | Both connector families blocked | Release windows align for deliberate assembly/disassembly |
| SERVICE, q = 16 mm | USB open; both Bambu ports covered | T-heads and the thumb head cannot pass their release windows |

Two T-keys from the retainer pass through narrow vertical slots in the mask. Their enlarged heads cannot withdraw through those slots. Wider release windows align only near q = 8 mm. Thus simply loosening the retainer screws in BUS or SERVICE does not remove its mechanical capture in the nominal model.

The slider has an integral enlarged thumb head. The front cover has a narrow motion slot and one enlarged release window at the neutral position. The cover cannot be pulled over the thumb head at either operating end state. Hard stops and both side guides are modeled as solid features; detent friction is not used as the exclusion mechanism. The model does **not** assign a tested material, force rating, wear life or universal cable envelope.

Assembly sequence, with all cables disconnected:

1. Seat the selected C3 on its sockets and place the rear frame on the front M2 mounting points. Confirm the underside arms do not hit pins or components.
2. Place the mask in its guide at q = 8 mm.
3. Slide the retainer toward the front so its T-heads pass through the rear-panel openings and the aligned mask release windows. Fit the two retainer fasteners.
4. Fit the front cover over the thumb head at q = 8 mm and install its four fasteners.
5. Move between BUS and SERVICE and confirm the guard, mask and module remain captive. This is an unpowered assembly check; it does not authorize connection to a printer or USB host.

Removal reverses the sequence from neutral. Any actual connected cable that permits neutral/release movement is a failed qualification result, regardless of whether it appears to latch correctly.

### Prototype fasteners

The CAD has **eight M2 clearance positions and eight nut pockets**: two for PCB-to-frame mounting, four for the front cover and two for the retainer. The current model uses Ø2.2 mm clearance holes and nominal 4.16 mm-across-flats hex pockets. Screw lengths, nut fit, washers, material and print tolerances are **not procurement-released**; choose and record them for the actual manufactured stack. Do not force an undersized nut pocket or compensate with a loose fastener.

## What was checked

`cad-checks.json` records actual computations against the exported source geometry:

- Each of the four designed parts is one valid solid.
- Each part's STEP reimports as one valid solid with matching volume; the assembly STEP also reimports as valid. All four STL meshes have zero open/nonmanifold edges and zero degenerate triangles under the recorded export check.
- Fixed parts and the moving mask have no positive-volume interference at q = 0, 3.5, 8, 12.3 and 16 mm.
- The fixed assembly does not collide with its stated board/module/header placeholders.
- Cross-section gauges at the mask are never admitted for USB and a bus port simultaneously at the sampled boundary/intermediate states.
- The retainer head and front-cover thumb capture release at neutral and remain blocked at the tested non-neutral positions.

For the explicitly assumed rectangular gauges, each bus section is admitted over q = 0..3.5 mm, USB over q = 12.3..16 mm, and the retainer releases over q = 7.7..8.3 mm. The nominal transverse deadband is **8.8 mm**. Those numbers describe the constructed gauges only. They contain **no** allowance for measured cable profile, angle, elastic deformation, guide wear or manufacturing tolerance.

The gauges are **not cable models**. In particular, they do not show that a rigid section occupies the blocking plane from first electrical make through final break. Actual cable insertion/withdrawal sweeps and contact timing remain essential. No new physical-qualification flag has been changed to true.

## Final qualification and agent handoff

**All tests requiring user participation belong at the end of the entire authorized implementation scope and all available AI verification.** Keep the physical cases below as executor `USER_FINAL`, phase `FINAL_QUALIFICATION`, result `NOT_RUN`, status `QUEUED_FOR_FINAL`. They are acceptance/release conditions, not prerequisites for the remaining independent CAD and packaging work.

Use one unpowered continuity fixture, isolated from both the printer and a computer. Record the exact CAD/artifact revision, printed material/process, actual fasteners, C3/socket revision and each cable sample. Before powered work, test J1 alone, J2 alone, both bus cables, USB in both orientations, partial insertion/withdrawal, all intermediate slider positions and the neutral release position. Record each relevant contact's first make/last break and force/position trace. Include attempts to loosen/remain-captured at the retainer and front cover, module lift/tilt, the thinnest qualified rigid sections, allowed angles, tolerance extremes and declared worn condition. Expected results are the packet's contact invariant and at least 1.0 mm residual axial blocking margin, together with a captured module/guard. On failure, disconnect all sources, record the failing sample/position, revise the affected geometry and repeat only the necessary final cases after AI checks.

The implementing orchestrator must maintain its stable ledger at **`C:\coding\ledgers\spoolwarden-bus-tag-reader-implementation-ledger.md`**. Canonical Spoolwarden plans belong under **`C:\CODING\.claude\scratch\plans\spoolwarden-bus-tag-reader-rev-b\`**. These archive files are transferable working copies; this cloud build does not write those Windows destinations. Read the root packet ledger/handoff before resuming and reconcile it with the actual checkout. The root orchestrator owns shared ledger edits.

Source evidence: the repository standard and shared socket footprint, the packet's `mechanical.json`, [Molex header drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43045/430450600_sd.pdf), and [NologoTech's pinned module dimensions](https://github.com/NologoTech/ESP32C3-Supermini/tree/bb8a46d2e65789ea287f21ef65e9d9b4587dacbe). Their measurements do not qualify the additional construction defaults listed above.
