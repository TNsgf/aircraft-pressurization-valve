# Geometric Reverse Engineering of an ATA 21 Aircraft Pressurization Valve

**Tobias Gabriel Nuñez** — Aerospace Engineering Student, Universidad Tecnológica Nacional, Facultad Regional Haedo, Argentina.

## What this is

A complete geometric reverse engineering of a Garrett/AiResearch aircraft pressurization valve (ATA 21), for which no OEM drawings were available. The package documents the dimensional survey, the restitution of a fractured main actuating stem, the parametric 3D models, and the 2D drawing sheets drafted to Argentine IRAM standards.

- 📄 **Paper** (10 pages): [`build/Informe_Ingenieria_Inversa_Bomba.pdf`](build/Informe_Ingenieria_Inversa_Bomba.pdf)
- 📐 **Drawing sheets** (34 sheets): [`drawings/ANEXO_LAMINAS_RECON_COMPLETO_META.pdf`](drawings/ANEXO_LAMINAS_RECON_COMPLETO_META.pdf)
- 💾 **CAD models** (32 parts + 1 assembly): [`cad/`](cad/)

## Dimensional authority tiers

Every dimension in the STEP models and drawing sheets is classified as:

| Tier | Source | Role in conflicts |
|---|---|---|
| **M** | Direct measurement on surviving geometry | Preserved whenever an interference arises |
| **F** | Fit with mating parts and assembly coherence | Yields only to M |
| **A** | Assigned by conservative engineering judgment | Adjusted to remove interference |

The tiers describe the **source of authority** of each dimension, not the proportion of dimensions. A single component may contain a mixture of M, F, and A values.

The only **Tier A** dimensions in the entire package are two values on the clevis fork of the main actuating stem (item 5), which was fractured in the as-received unit. See §3.2 of the paper.

## ⚠️ Important disclaimer

This work is **for educational and documentation purposes only**. It is not approved technical data. It must not be used to manufacture, repair, overhaul, or return to service any flight hardware. See the full disclaimer on page 1 of the paper.

## License

This work is licensed under **CC BY 4.0**. See [`LICENSE`](LICENSE).

## Build the paper (optional)

Requires Python + LaTeX (latexmk, pdflatex) + bibtex.

```bash
python build.py