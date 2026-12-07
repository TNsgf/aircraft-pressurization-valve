# Geometric Reverse Engineering of an ATA 21 Aircraft Pressurization Valve

**Tobias Gabriel Nuñez** — Aerospace Engineering Student, Universidad Tecnológica Nacional, Facultad Regional Haedo, Argentina.

---

### 🇦🇷 Resumen en Español (Para no programadores)

Este repositorio contiene el proyecto final de reconstrucción geométrica (ingeniería inversa) de una válvula de presurización de aeronave Garrett/AiResearch (ATA 21), sin planos originales.

**¿No estás familiarizado con GitHub?** No hay problema. Para descargar todo el proyecto (paper, planos y CAD) en un solo archivo, buscá la sección **Releases** a la derecha de tu pantalla y hacé clic en el código fuente (ZIP):

![Guía de descarga](assets/images/guia_descarga.png)

* 📄 **Paper técnico (en inglés):** [Descargar PDF](build/Informe_Ingenieria_Inversa_Bomba.pdf)
* 📐 **Planos de ingeniería (34 hojas):** [Descargar PDF](drawings/ANEXO_LAMINAS_RECON_COMPLETO_META.pdf) *(La hoja 01 es el despiece / Exploded View)*
* 💾 **Modelos 3D (CAD):** Ver la carpeta [CAD/](CAD/)

---

## 📌 Overview (English)

A complete geometric reverse engineering of a Garrett/AiResearch aircraft pressurization valve (ATA 21), for which no OEM drawings were available. The package documents the dimensional survey, the restitution of a fractured main actuating stem, the parametric 3D models, and the 2D drawing sheets drafted to Argentine IRAM standards.

## 📂 Project Contents

- 📄 **Technical Paper** (10 pages): [`build/Informe_Ingenieria_Inversa_Bomba.pdf`](build/Informe_Ingenieria_Inversa_Bomba.pdf)
- 📐 **Drawing Sheets** (34 sheets): [`drawings/ANEXO_LAMINAS_RECON_COMPLETO_META.pdf`](drawings/ANEXO_LAMINAS_RECON_COMPLETO_META.pdf) *(Sheet 01 is the Exploded View / BOM)*
- 💾 **CAD Models** (32 parts + 1 assembly): [`CAD/`](CAD/) (See the [CAD README](CAD/README.md) for item mapping)

## ⚖️ Dimensional Authority Tiers

Every dimension in the STEP models and drawing sheets is classified as:

| Tier | Source | Role in conflicts |
|---|---|---|
| **M** | Direct measurement on surviving geometry | Preserved whenever an interference arises |
| **F** | Fit with mating parts and assembly coherence | Yields only to M |
| **A** | Assigned by conservative engineering judgment | Adjusted to remove interference |

The tiers describe the **source of authority** of each dimension, not the proportion of dimensions. A single component may contain a mixture of M, F, and A values.

The only **Tier A** dimensions in the entire package are two values on the clevis fork of the main actuating stem (item 5), which was fractured in the as-received unit. See §3.2 of the paper for the full methodology.

## ⚠️ Important Disclaimer

This work is **for educational and documentation purposes only**. It is not approved technical data. It must not be used to manufacture, repair, overhaul, or return to service any flight hardware. See the full disclaimer on page 1 of the technical paper.

## 🛠️ Build & Metadata Automation (Optional)

**Building the Paper:**
To recompile the LaTeX source and regenerate the paper PDF, you need Python, LaTeX (latexmk, pdflatex), and BibTeX installed. 

```bash
python build.py