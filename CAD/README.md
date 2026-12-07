# CAD Models - ATA 21 Pressurization Valve

This folder contains the 32 individual part models and 1 master assembly reconstructed during the reverse engineering process, exported in `.step` format.

## 📁 Folder Structure

- `parts/` — One STEP file per component, named `item_NN_component_name.step`.
- `assembly/` — The master assembly (`IR-ATA21-VLV-ASSEMBLY.step`), referencing all parts relative to the lower chamber housing (item 9).

## 📋 Bill of Materials (BOM) Mapping

Item numbers match the Exploded View (Figure 2) and Table 2 of the technical paper. Standard fasteners and auxiliary hardware (items 11–14, 17–19, 22, 24, 28–31) are also included in the `parts/` folder.

> **Note on quantities:** There are 32 individual STEP files, corresponding to 32 unique item numbers. However, the physical assembly contains multiple instances of some components (e.g., item 11 has a quantity of 4, item 12 has a quantity of 8). The STEP files represent the geometry of each unique part; the master assembly reflects the required physical quantities.

| Item | Component Description |
|---|---|
| 01 | Upper valve housing |
| 02 | 45° elbow fitting (AN823) |
| 03 | Diaphragm support cup |
| 04 | Flexible diaphragm |
| 05 | Main actuating stem |
| 06 | Helical compression spring |
| 07 | Adjustment washer |
| 08 | Lower spring seat |
| 09 | Lower valve housing (global datum) |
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

## ⚖️ Dimensional Authority Tiers

Each dimension in these models is classified as **M** (measured), **F** (fit-derived), or **A** (assigned). See the main README and §2.4 of the paper for the methodology.

**The only Tier A dimensions in the entire package are two values on the clevis fork of item 5** (the axial position of the pin-bore centerline and the retaining wall ligament above it). 

> ⚠️ **Note for reusers:** If you reuse these models for anything that depends on the exact clevis height of item 5, treat those two Tier A values as placeholders and re-derive them based on your own requirements.

## 🧪 Material Assumptions

Materials are **assumptions** based on non-destructive screening (magnet response, relative weight, surface oxidation patterns). Specific alloy designations were not verified. See §2.5 of the paper for details.

## 📄 License

This work is licensed under CC BY 4.0. See the root [`LICENSE`](../LICENSE) file.