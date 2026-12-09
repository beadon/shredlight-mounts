# Print settings

The parts are printed on an **Original Prusa MK4 (Input Shaper), 0.4 mm nozzle**, in PrusaSlicer,
with the profile below. The support settings matter most: they're tuned so supports break away cleanly.

## Profile

Based on the system profile **0.20mm SPEED @MK4IS 0.4**, saved as a copy, with filament **Generic PLA**.
(PETG or ASA hold up better in the sun and near a hot motor; see the README.)

**Front truck saddles from m15 on (and keepers): PETG.** A PLA m14 saddle cracked from road shock (see the README).
Use the **Generic PETG** filament profile, with **4 perimeters** and **40 % gyroid infill** for the saddle, so the
receiver's rails and backbone are mostly solid wall. Everything else below is unchanged.

| Setting | Value |
|---|---|
| Layer height / first layer | 0.2 mm / 0.2 mm |
| Perimeters | 2 |
| Top / bottom solid layers | 5 / 3 |
| Infill | 15–20 %, grid |
| Seam | aligned |
| Brim, skirt | none |

### Support material (Print Settings → Support material)

| Setting | Value |
|---|---|
| Generate support material | on |
| Auto generated supports | on |
| Overhang threshold | 40° |
| Enforce support for the first | 0 layers |
| Raft layers | 0 |
| Style | **Organic** |
| Top contact Z distance | **0.25 mm** |
| Bottom contact Z distance | same as top |
| Pattern | rectilinear, 2 mm spacing, 0° |
| With sheath around the support | off |
| Top interface layers | 2 |
| Bottom interface layers | 0 (off) |
| Interface pattern | default, **0.3 mm** spacing |
| Interface loops | off |
| Support on build plate only | **on** |
| XY separation between an object and its support | **0.6 mm** |
| Don't support bridges | **on** |
| Organic: max / preferred branch angle | 40° / 25° |
| Organic: branch diameter, angle, double-wall diameter | 2 mm, 5°, 8 mm |
| Organic: tip diameter, branch distance, density | 0.8 mm, 1, 30 % |

The 0.25 mm top contact gap, the 0.6 mm XY gap, the sparse 0.3 mm interface and "don't support
bridges" are what let supports snap off cleanly. "Build plate only" keeps supports out of pockets and
channels that would be hard to clear.

## Per part

All STLs are exported in their print orientation; slice them without rotating.

- **Receivers** (`out/shredlight_mount_*_v7.stl`): lip down. Supports off.
- **Front truck saddles** (`out/truck/truck_mount_*_m19_saddle.stl`): receiver face down, in PETG (above). Designed to
  need little support: the flange channel's roof is chamfered at 45° up to a ~15 mm bridge, which sags
  slightly but doesn't affect the fit (it sits ~6 mm above the flange's path). With the profile above,
  "don't support bridges" leaves it unsupported; for a cleaner roof, block supports in the channel. m15's backbone
  carries that roof along the whole receiver, so any sag runs its full length; it still doesn't touch the flange.
  Auto supports also grow one tree up into the screw-head recess, to the flat ring the head (and its
  spring washer) clamps on: as printed it faces down, tilted ~21°, but it's only 1.75 mm wide. Paint a
  **support blocker** on it: it prints fine unsupported, and a tree there would scar the clamping face.
- **Front truck saddles m21** (`out/truck/truck_mount_*_m21_saddle.stl`; m20 the same): as m19, but print them **solid (100 % infill)**,
  the same per-object override as the keepers below, or at least 5–6 perimeters. A 3D-honeycomb m19 saddle broke
  through its front arm when pushed into a post (2026-11-26), and the fracture face was mostly infill.
- **Front truck saddles m33** (`out/truck/truck_mount_*_m33_saddle.stl`; m22-m24 the same): as m21, solid PETG, plus
  **an outer brim (Skirt and brim → Brim type *Outer brim only*, 5 mm)** and **a draft shield (Skirt and brim → Skirts
  1 loop, Draft shield *Enabled*)**. The m24 left saddle's face curled up off the bed at its nose-end outboard corner,
  about 25 mm in (2026-12-08): a solid 87 mm long part printed with no brim, in open air with drafts. Trim the brim off the
  face's outer edges, which are outside the light's seat. Clean the sheet with dish soap and hot water, and let the bed
  cool completely before taking the part off, so prying doesn't bend the 1.6 mm lip. m33 also raises the channel floor's
  bridge on 45° chamfers (8.2 mm span, 9.6 mm clear of the flange): m24's 27.4 mm floor bridge sagged ~0.95 mm into
  the flange's path. Two 4 mm vents run from the pocket's closed end out through the back; they are teardrops with
  a 45° point on top as printed and need no support. Supports are as m24's: trees only around the screw hole.
  Don't print m29: a sealed 0.3 mm hollow slab behind its pocket fill weakens the lip's closed end (fixed in m32). m32 drew a tree under the 45° slope below the hook boss on the tail-facing wall; m33 makes it 60°.
- **Keepers** (`out/truck/truck_mount_*_m21_keeper.stl`, the same part as m18–m20's): **standing on the keeper's upper end** (m17), screw
  axis level, so the screw's pull and the keeper's bending run along the layers. m16 printed flat, and both keepers
  split round the nut. Supports off: the nut pocket's roof is a short flat bridge, and the screw hole has a 45° teardrop top.
  It stands 20 mm tall on about 39 × 6.5 mm, but prints fine without a brim (2026-11-23). PETG, printed **solid (100 % infill)**: select both
  keepers in the object list, right-click → Add settings → Infill → Fill density, and set 100 %. The saddles keep the
  global infill (3D honeycomb at 20 % also works for them). Solid m18 keepers made a very strong joint (2026-11-23).
- **Rear split shoe r7** (`out/rear/rear_mount_r7.stl`, or the bar-less `rear_shoe_test_r7.stl`, and `rear_lower_r7.stl`):
  the upper part prints like r6 (the test shoe top face down, plug up). Auto supports grow one tree up the screw's
  counterbore to the head's seat: paint a support blocker there. The lower part prints on its flat bottom with
  **supports off** and **a pause to seal in the nut**: its hex pocket runs from 0.4 to 3.8 mm above the bed.
  In PrusaSlicer's preview, drag the layer slider to 4.00 mm (with 0.2 mm layers; check the 3.80 layer still
  shows the open pocket), right-click the + and *Add pause print*. At the pause, drop a plain M4 nut in (flat,
  either way up) and resume; the next layers bridge across it. PETG.
- **Dummy charging-port cover v6** (`out/rear/dummy_charge_cover_v6.stl`): **top face up**, as exported, so the
  top is the clean face. A 60° chamfer under the rim's overhang and the filled notch leave supports only under
  the port hole's roof (about 15 mm across): paint a support blocker there and it bridges. PETG.
- **Rear light mount** (`out/rear/rear_mount_r6.stl`): receiver faces down, the shoe and its plug
  pointing up. Supports off: what overhangs is the two chamfered channel-roof bridges, the nut slot's
  ceiling and near-level round holes (the r4 shoe printed this way cleanly).

## Checking supports without the GUI

`slice_check.py` slices STLs with the PrusaSlicer Flatpak's command line, using the support
settings above, and reports where the supports land, in the STL's own coordinates and banded by
height. That's enough to tell which feature a tree is reaching for before opening the slicer.

```sh
.venv/bin/python slice_check.py out/truck/truck_mount_left_m19_saddle.stl out/truck/truck_mount_left_m19_keeper.stl
```

How it works, in case it needs fixing:

- The command is `flatpak run --command=prusa-slicer --filesystem=<dir> com.prusa3d.PrusaSlicer -g
  <support flags> --center 125,105 -o out.gcode part.stl`. `--command=prusa-slicer` is needed;
  the Flatpak's default entry point starts the GUI and exits silently.
- The Flatpak can't see `/tmp`, so files are staged in `~/.cache/shredlight-slice-check/`.
- Loading the saved print profile (`--load "0.20mm SPEED @MK4IS 0.4 - Copy.ini"`) segfaults the
  CLI (PrusaSlicer 2.9.7), so the support settings are passed as flags and everything else is
  PrusaSlicer's default. It's a check of where supports go, not the real print.
- Support moves are read from the G-code's `;TYPE:Support material` sections and shifted back by
  the centring offset into STL coordinates.
