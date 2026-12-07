# =============================================================================
# build.py — Compiles the LaTeX report and produces the final PDF using latexmk.
#
# latexmk orchestrates the full chain automatically:
#   pdflatex → bibtex/biber → pdflatex → pdflatex (as many passes as needed)
#
# Flow:
#   1. Check that latexmk and pdflatex are available.
#   2. Run latexmk once (it handles all passes + bibliography internally).
#   3. Copy the resulting PDF from build/temp/ to build/ with the final name.
#
# Usage:
#   python build.py
#
# Exit codes:
#   0 → successful build
#   1 → failure (tool missing, compile error, timeout, etc.)
# =============================================================================

import logging
import shutil
import subprocess
import sys
from pathlib import Path

# =============================================================================
# CONFIGURATION: paths and file names
# =============================================================================
# ROOT_DIR: folder where this script lives (project root).
# SRC_DIR:  folder holding the .tex sources.
# BUILD_DIR: output folder (final PDF).
# TEMP_DIR:  folder for intermediate artifacts (.aux, .log, .toc, .pdf, etc.).
ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
BUILD_DIR = ROOT_DIR / "build"
TEMP_DIR = BUILD_DIR / "temp"

# MAIN_TEX: main .tex file (relative to SRC_DIR).
# FINAL_PDF_NAME: name used to publish the PDF under BUILD_DIR.
MAIN_TEX = "main.tex"
FINAL_PDF_NAME = "Informe_Ingenieria_Inversa_Bomba.pdf"

# TIMEOUT_S: max time for the entire latexmk run (seconds).
# Larger than the old per-pass timeout because latexmk runs several passes
# internally, plus bibtex/biber, within a single subprocess call.
TIMEOUT_S = 300


# =============================================================================
# MAIN FUNCTION: compilar()
# =============================================================================
def compilar(tex: str = MAIN_TEX, salida: str = FINAL_PDF_NAME) -> bool:
    """
    Compile the given .tex with latexmk and copy the resulting PDF
    to BUILD_DIR/salida.

    Returns True if the PDF was generated successfully, False otherwise.
    """

    # --- 1. Sanity check: required tools must be on PATH ------------------
    # latexmk calls pdflatex internally, so both must be available.
    # bibtex/biber are not checked here: latexmk invokes them only when the
    # document actually uses a bibliography, and reports a clear error if missing.
    for tool in ("latexmk", "pdflatex"):
        if shutil.which(tool) is None:
            logging.error("%s is not installed or not on PATH.", tool)
            return False

    # --- 2. Create output folders if they don't exist ---------------------
    BUILD_DIR.mkdir(exist_ok=True)
    TEMP_DIR.mkdir(parents=True, exist_ok=True)

    # --- 3. Build the latexmk command -------------------------------------
    # -pdf:                     produce PDF via pdflatex
    # -interaction=nonstopmode: forwarded to pdflatex (no prompts on errors)
    # -halt-on-error:           forwarded to pdflatex (abort on first real error)
    # -file-line-error:         forwarded to pdflatex (errors as "file:line: msg")
    # -outdir:                  send .aux/.log/.pdf/etc. to TEMP_DIR
    cmd = [
        "latexmk",
        "-pdf",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-file-line-error",
        f"-outdir={TEMP_DIR}",
        tex,
    ]

    # --- 4. Run latexmk (single call, all passes handled internally) ------
    # latexmk reads the .aux/.bbl/.toc files after each pass to decide whether
    # another pass (or bibtex/biber) is still needed. This replaces the manual
    # `for pasada in range(1, MAX_PASSES + 1)` loop from the previous version.
    logging.info("Running latexmk (this may run pdflatex several times)...")
    try:
        r = subprocess.run(
            cmd,
            cwd=SRC_DIR,          # run from src/ so relative paths resolve
            capture_output=True,  # capture stdout/stderr instead of inheriting
            text=True,            # return str instead of bytes
            encoding="utf-8",     # .tex files are usually UTF-8
            errors="replace",     # don't crash on invalid bytes
            timeout=TIMEOUT_S,    # prevent infinite hangs
        )
    except subprocess.TimeoutExpired:
        logging.error("latexmk exceeded the %ss timeout.", TIMEOUT_S)
        return False

    # --- 4a. If latexmk failed, dump the log and bail out -----------------
    if r.returncode != 0:
        log = TEMP_DIR / f"{Path(tex).stem}.log"
        logging.error("latexmk reported a failure (exit code %d).", r.returncode)

        # Prefer the actual .log file (more complete) over stdout.
        if log.exists():
            logging.error(
                "%s",
                "\n".join(log.read_text(errors="replace").splitlines()[-30:]),
            )
        else:
            logging.error(
                "%s",
                "\n".join(r.stdout.splitlines()[-25:]),
            )
        return False

    # --- 5. Locate the PDF produced by latexmk ----------------------------
    # latexmk names the PDF after the input .tex, inside TEMP_DIR.
    pdf_tmp = TEMP_DIR / f"{Path(tex).stem}.pdf"
    if not pdf_tmp.exists():
        logging.error("No PDF was produced at %s", pdf_tmp)
        return False

    # --- 6. Copy to the final location with the definitive name -----------
    try:
        # copy2 preserves metadata (timestamps, permissions).
        shutil.copy2(pdf_tmp, BUILD_DIR / salida)
    except OSError as e:
        # Common on Windows if the destination PDF is open in a viewer.
        logging.error("Could not copy the PDF: %s", e)
        return False

    # --- 7. Success -------------------------------------------------------
    logging.info("PDF successfully generated at %s", BUILD_DIR / salida)
    return True


# =============================================================================
# ENTRY POINT
# =============================================================================
if __name__ == "__main__":
    # --- Configure logging with a readable format ------------------------
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%H:%M:%S",
    )

    # --- Run and propagate the result as the process exit code -----------
    exito = compilar()
    sys.exit(0 if exito else 1)