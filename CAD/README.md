# CAD models

32 individual part models + 1 master assembly, in STEP format.

## Folder structure

- `parts/` — one STEP file per component, named `item_NN_short_name.step`
- `assembly/` — the master assembly, referencing all parts relative to the lower chamber housing (item 9)

## Naming

Item numbers match the exploded view (Figure 2) and the paper's Table 2:

| Item | Component |
|---|---|
| 1 | Upper valve housing |
| 2 | 45° elbow fitting (AN823) |
| 3 | Diaphragm support cup |
| 4 | Flexible diaphragm |
| 5 | Main actuating stem |
| 6 | Helical compression spring |
| 7 | Adjustment washer |
| 8 | Lower spring seat |
| 9 | Lower valve housing (global datum) |
| 10 | Bent structural bracket |
| 15 | Butterfly pivot subassembly |
| 16 | Shaft return helical spring |
| 20 | Conical compression spring |
| 21 | Articulation fork |
| 23 | Main valve body |
| 25 | Upper shutter disc |
| 26 | Shutter seal ring |
| 27 | Lower shutter disc |
| 32 | Cylindrical guide pin |

Standard unified fasteners (items 11–14, 17–19, 22, 24, 28–31) are also included.

## Dimensional authority tiers

Each dimension in these models is classified as **M** (measured), **F** (fit-derived), or **A** (assigned). See the main README and §2.4 of the paper.

**The only Tier A dimensions in the entire package are two values on the clevis fork of item 5** (the axial position of the pin-bore centerline and the retaining wall ligament above it). If you reuse these models for anything that depends on the exact clevis height of item 5, treat those two values as placeholders and re-derive them.

## Material assumptions

Materials are **assumptions** based on non-destructive screening (magnet response, relative weight, surface oxidation patterns). Specific alloy designations were not verified. See §2.5 of the paper.

## License

CC BY 4.0. See the root `LICENSE` file.