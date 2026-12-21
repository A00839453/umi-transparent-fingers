# FDM prints (Bambu Lab X1E, Bambu Studio)

All FDM printing in the study used the **Bambu Lab X1E** with **Bambu Studio**.

## Opaque flexible: orange TPU 95A (baseline)

- Filament: **Overture High Speed TPU, orange, 95A**, 1.75 mm.
  - Label ranges: nozzle 220 to 240 C, bed 25 to 60 C, 60 to 90 mm/s, fan on.
  - This is **not** the UMI guide's Polymaker TPU 95A: same hardness, different brand and formulation.
- Bambu Studio:
  - nozzle 0.4 mm, flow Standard, Smooth PEI plate;
  - process **"0.16mm Optimal @BBL X1C - TPU"**: layer 0.16 mm, first layer 0.1 mm, line width 0.42 mm (first layer 0.5 mm);
  - filament slot 5 "OVERTURE TPU".
- The UMI hardware guide says nozzle 0.6 mm, layer 0.3 mm, infill 100% lines, 255 C, fan 0%. **Those values were not used.**
- Not recorded: the nozzle and bed temperatures actually set, speeds, walls and infill.

## Opaque rigid: orange PLA Basic

- Two mirrored fingers on one plate, lugs on the outer sides, lying on a broad face (the 25.8 mm thickness is vertical).
- Printer: X1E, 0.4 mm nozzle, **Smooth PEI** plate. Process **"0.16mm High Quality @BBL X1C"** with:

  | Setting | Value |
  |---|---|
  | Layers | 0.16 mm (first layer 0.20 mm), 161 layers, 25.80 mm tall |
  | Walls | 2 loops, Classic generator, inner/outer order, detect thin wall off |
  | Shells | top 6 layers (1 mm), bottom 4 layers |
  | Infill | **100% rectilinear** at 45 deg, anchor 400% (max 20), infill/wall overlap 15% |
  | Other | no ironing, no fuzzy skin, supports off, raft 0, skirt 0, brim auto 5 mm (0.1 mm gap), print by layer |
  | Acceleration (mm/s2) | normal 4000, travel 10000, first-layer travel 6000, first layer 500, outer wall 2000, top 2000 |
  | Speeds | profile defaults (not changed) |

- Filament: profile "Bambu PLA Basic @BBL X1C", orange, slot 1.

  | Setting | Value |
  |---|---|
  | Flow ratio | 0.98 |
  | Density | 1.26 g/cm3 |
  | Nozzle | 220 C |
  | Plate (Smooth PEI) | 55 C |
  | Max volumetric speed | 21 mm3/s |
  | Fan | 0% on the first layer, then up to 100%, keep fan on, slow down for cooling (min 20 mm/s), overhang fan 100%, auxiliary fan 70% |

- Result of the slicer: 38.25 m / 115.92 g of filament (about 46 mL per finger), 6 h 12 min.

## Translucent PETG tests (ruled out)

Photos: [05-photos.md](05-photos.md#tests-1-to-5-finned-finger-petg-fdm-and-clear-v5-sla).


Tried before SLA, to see whether FDM can make a clear finger. It cannot: PETG stays translucent (frosted) because of the layer lines and internal walls.

| Test | Date | Changes | Result |
|---|---|---|---|
| 1 | 29 Oct | Profile "0.08mm Extra Fine @BBL X1C - Transparent" at 0.1 mm layers, PolyLite PETG, 255 C nozzle, 70 C bed, flow 0.95, fan 40-90%, 20 mm/s everywhere, 100% Aligned Rectilinear infill, top 9 / bottom 7 layers. Filament not dried (AMS humidity 42-48%). | Frosted white, text behind almost unreadable |
| 2 | 2-4 Nov | Filament dried (AMS HT, 70 C, 5 h, to ~24%); flow 1.01; **all fans off**; rest the same (preset "PolyLite PETG @BBL X1C - A") | Somewhat clearer (text readable through the finned face), thick edge still translucent, more stringing |

Untested ideas: 245-250 C nozzle, more retraction, ironing, 0.08 mm layers. If PETG is used again, print all fingers of a condition with one settings version.
