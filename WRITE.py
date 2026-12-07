"""Embed standard PDF /Info and XMP metadata in a drawing-package PDF.

Dependency:
    python -m pip install --upgrade pypdf

Uso:
    python WRITE.py

Salida:
    - ANEXO_LAMINAS_RECON_COMPLETO_META.pdf
    - Verificacion con pypdf (siempre) y con ExifTool (si esta disponible).
"""

from __future__ import annotations

import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5
from xml.dom.minidom import Document

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject


# =============================================================================
# Configuration — edit these values when preparing another release
# =============================================================================
INPUT_PDF = Path("drawings/ANEXO_LAMINAS_RECON_COMPLETO.pdf")
OUTPUT_PDF = Path("drawings/ANEXO_LAMINAS_RECON_COMPLETO_META.pdf")

DOC_TITLE = "ATA 21 Pressurization Valve - Technical Drawing Package"
DOC_AUTHOR = "Tobias Gabriel Nuñez"
DOC_SUBJECT = (
    "Geometric Reverse Engineering Technical Annex "
    "(34 Sheets, ISO-E / IRAM 4501)"
)
DOC_KEYWORDS = [
    "ATA 21",
    "Pressurization Valve",
    "Reverse Engineering",
    "CAD",
    "Garrett",
    "AiResearch",
    "CC BY 4.0",
]

# ---------------------------------------------------------------------------
# Authentication / provenance — DO NOT remove.
# ---------------------------------------------------------------------------
# DOC_IDENTIFIER is the stable identity of this document across revisions.
# Do not change it between revisions; only bump DOC_REVISION and update
# DOC_STATUS.
DOC_IDENTIFIER = "IR-ATA21-VLV-ANNEX-2026"
DOC_REVISION = "1.0"
DOC_STATUS = "Initial Publication"
DOC_PRODUCER = "pypdf"

LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
COPYRIGHT_NOTICE = f"© 2026 {DOC_AUTHOR}. Licensed under CC BY 4.0."
USAGE_TERMS = (
    "This work is licensed under the Creative Commons Attribution 4.0 "
    "International License. "
    "https://creativecommons.org/licenses/by/4.0/"
)

# XMP namespaces
NS_DC = "http://purl.org/dc/elements/1.1/"
NS_XMP = "http://ns.adobe.com/xap/1.0/"
NS_XMPMM = "http://ns.adobe.com/xap/1.0/mm/"
NS_XMPRIGHTS = "http://ns.adobe.com/xap/1.0/rights/"
NS_PDF = "http://ns.adobe.com/pdf/1.3/"
NS_RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"

XPACKET_ID = "W5M0MpCehiHzreSzNTczkc9d"
UTF8_BOM = b"\xef\xbb\xbf"


# =============================================================================
# Helpers
# =============================================================================
def ensure_timezone(value: datetime) -> datetime:
    """Treat a naive PDF date as UTC; preserve an explicit timezone otherwise."""
    if value.tzinfo is None or value.utcoffset() is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def format_xmp_date(value: datetime) -> str:
    """ISO 8601 UTC timestamp for XMP."""
    value = ensure_timezone(value).astimezone(timezone.utc)
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def format_pdf_date(value: datetime) -> str:
    """PDF 1.7 date string: D:YYYYMMDDHHmmSS+00'00' (UTC)."""
    value = ensure_timezone(value).astimezone(timezone.utc)
    return value.strftime("D:%Y%m%d%H%M%S+00'00'")


def append_text_element(document: Document, parent, qualified_name: str, value: str):
    """Append a text element; DOM text nodes escape XML-sensitive characters."""
    el = document.createElement(qualified_name)
    el.appendChild(document.createTextNode(value))
    parent.appendChild(el)
    return el


def append_rdf_array(
    document: Document,
    parent,
    property_name: str,
    container_name: str,
    values: list[str],
    language: str | None = None,
):
    """Append an RDF Seq/Bag/Alt property."""
    prop = document.createElement(property_name)
    container = document.createElement(container_name)
    for value in values:
        item = document.createElement("rdf:li")
        if language:
            item.setAttribute("xml:lang", language)
        item.appendChild(document.createTextNode(value))
        container.appendChild(item)
    prop.appendChild(container)
    parent.appendChild(prop)
    return prop


# =============================================================================
# XMP packet
# =============================================================================
def build_xmp_packet(
    creator_tool: str,
    create_date: datetime,
    modify_date: datetime,
    document_id: str,
    instance_id: str,
) -> bytes:
    """Build a standards-shaped XMP packet that ExifTool will accept."""
    document = Document()

    xmpmeta = document.createElement("x:xmpmeta")
    xmpmeta.setAttribute("xmlns:x", "adobe:ns:meta/")
    document.appendChild(xmpmeta)

    rdf = document.createElement("rdf:RDF")
    rdf.setAttribute("xmlns:rdf", NS_RDF)
    xmpmeta.appendChild(rdf)

    desc = document.createElement("rdf:Description")
    desc.setAttribute("rdf:about", "")
    desc.setAttribute("xmlns:dc", NS_DC)
    desc.setAttribute("xmlns:xmp", NS_XMP)
    desc.setAttribute("xmlns:xmpMM", NS_XMPMM)
    desc.setAttribute("xmlns:xmpRights", NS_XMPRIGHTS)
    desc.setAttribute("xmlns:pdf", NS_PDF)
    rdf.appendChild(desc)

    # Dublin Core
    append_rdf_array(document, desc, "dc:title", "rdf:Alt", [DOC_TITLE], "x-default")
    append_rdf_array(document, desc, "dc:creator", "rdf:Seq", [DOC_AUTHOR])
    append_rdf_array(document, desc, "dc:description", "rdf:Alt", [DOC_SUBJECT], "x-default")
    append_rdf_array(document, desc, "dc:rights", "rdf:Alt", [COPYRIGHT_NOTICE], "x-default")
    append_text_element(document, desc, "dc:identifier", DOC_IDENTIFIER)
    append_rdf_array(document, desc, "dc:subject", "rdf:Bag", DOC_KEYWORDS)
    append_text_element(document, desc, "dc:format", "application/pdf")

    # XMP basic + PDF schema
    append_text_element(document, desc, "xmp:CreateDate", format_xmp_date(create_date))
    append_text_element(document, desc, "xmp:ModifyDate", format_xmp_date(modify_date))
    append_text_element(document, desc, "xmp:MetadataDate", format_xmp_date(modify_date))
    append_text_element(document, desc, "xmp:CreatorTool", creator_tool)
    append_text_element(document, desc, "pdf:Producer", DOC_PRODUCER)
    append_text_element(document, desc, "pdf:Keywords", ", ".join(DOC_KEYWORDS))

    # XMP Media Management — authentication / provenance
    append_text_element(document, desc, "xmpMM:DocumentID", document_id)
    append_text_element(document, desc, "xmpMM:InstanceID", instance_id)
    append_text_element(document, desc, "xmpMM:VersionID", DOC_REVISION)

    # XMP Rights
    append_text_element(document, desc, "xmpRights:Marked", "True")
    append_text_element(document, desc, "xmpRights:WebStatement", LICENSE_URL)
    append_rdf_array(document, desc, "xmpRights:UsageTerms", "rdf:Alt", [USAGE_TERMS], "x-default")
    append_rdf_array(document, desc, "xmpRights:Owner", "rdf:Bag", [DOC_AUTHOR])

    # toxml() SIN encoding -> no incluye <?xml?>, que ExifTool rechaza dentro del xpacket.
    xml_body = xmpmeta.toxml().encode("utf-8")

    packet = (
        b'<?xpacket begin="' + UTF8_BOM + b'" id="' + XPACKET_ID.encode("ascii") + b'"?>\n'
        + xml_body
        + b'\n<?xpacket end="w"?>'
    )

    # Guardas: si alguien reintroduce el bug, falla aca y no en produccion.
    assert packet.startswith(b'<?xpacket begin="' + UTF8_BOM), "Falta BOM UTF-8 inicial."
    assert b"<?xml" not in packet, "Hay <?xml?> dentro del xpacket (ExifTool lo rechaza)."
    assert packet.rstrip().endswith(b'<?xpacket end="w"?>'), "Falta cierre xpacket."
    return packet


# =============================================================================
# XMP placement
# =============================================================================
def embed_xmp_packet(writer: PdfWriter, packet: bytes) -> None:
    """Place the XMP packet as /Catalog/Metadata, as required by ISO 16684-1.

    Explicit /Type and /Subtype are mandatory; without them ExifTool silently
    ignores the stream and reports only the classic /Info dictionary.
    """
    stream = DecodedStreamObject()
    stream.set_data(packet)
    stream[NameObject("/Type")] = NameObject("/Metadata")
    stream[NameObject("/Subtype")] = NameObject("/XML")
    ref = writer._add_object(stream)
    writer._root_object[NameObject("/Metadata")] = ref


# =============================================================================
# Verification layers
# =============================================================================
def verify_xmp_stream_shape(pdf_path: Path) -> None:
    """Structural check of /Catalog/Metadata and the xpacket wrapper."""
    reader = PdfReader(str(pdf_path))
    catalog = reader.root_object

    if "/Metadata" not in catalog:
        raise RuntimeError("El /Catalog del PDF generado no contiene /Metadata.")

    stream = catalog["/Metadata"].get_object()
    if stream.get("/Type") != "/Metadata":
        raise RuntimeError("Stream /Metadata sin /Type /Metadata.")
    if stream.get("/Subtype") != "/XML":
        raise RuntimeError("Stream /Metadata sin /Subtype /XML.")

    data = stream.get_data()
    if not data.startswith(b'<?xpacket begin="' + UTF8_BOM):
        raise RuntimeError("XMP sin xpacket begin + BOM UTF-8 al inicio.")
    if b"<?xml" in data:
        raise RuntimeError("Hay <?xml?> dentro del xpacket (ExifTool lo rechaza).")
    if not data.rstrip().endswith(b'<?xpacket end="w"?>'):
        raise RuntimeError("XMP sin cierre <?xpacket end=\"w\"?>.")


def verify_xmp_fields(pdf_path: Path, document_id: str, instance_id: str) -> None:
    """Read back XMP via pypdf and check the authentication identifiers."""
    reader = PdfReader(str(pdf_path))
    xmp = reader.xmp_metadata
    if xmp is None:
        raise RuntimeError("pypdf no pudo releer el bloque XMP del PDF generado.")

    if xmp.dc_identifier != DOC_IDENTIFIER:
        raise RuntimeError(
            f"dc:identifier = {xmp.dc_identifier!r}, esperado {DOC_IDENTIFIER!r}."
        )
    if xmp.xmpmm_document_id != document_id:
        raise RuntimeError(
            f"xmpMM:DocumentID = {xmp.xmpmm_document_id!r}, esperado {document_id!r}."
        )
    if xmp.xmpmm_instance_id != instance_id:
        raise RuntimeError(
            f"xmpMM:InstanceID = {xmp.xmpmm_instance_id!r}, esperado {instance_id!r}."
        )


def verify_info_fields(pdf_path: Path) -> None:
    """Read back /Info via pypdf and check the authentication identifiers."""
    reader = PdfReader(str(pdf_path))
    info = reader.metadata
    if info is None:
        raise RuntimeError("El PDF generado no tiene diccionario /Info.")

    expected = {
        "/Title": DOC_TITLE,
        "/Author": DOC_AUTHOR,
        "/Subject": DOC_SUBJECT,
        "/Creator": info.get("/Creator", ""),  # valor derivado del original
        "/Producer": DOC_PRODUCER,
        "/Copyright": COPYRIGHT_NOTICE,
        "/License": LICENSE_URL,
        "/DocumentID": DOC_IDENTIFIER,
        "/Revision": DOC_REVISION,
        "/Status": DOC_STATUS,
    }
    for key, want in expected.items():
        got = info.get(key)
        if got is None:
            raise RuntimeError(f"/Info no contiene {key}.")
        if str(got) != str(want):
            raise RuntimeError(f"/Info {key} = {got!r}, esperado {want!r}.")


def find_exiftool() -> str | None:
    """Locate exiftool on PATH, or fall back to the current directory (Windows)."""
    for name in ("exiftool", "exiftool.exe"):
        found = shutil.which(name)
        if found:
            return found
    for name in ("exiftool.exe", "exiftool(-k).exe", "exiftool"):
        local = Path.cwd() / name
        if local.is_file():
            return str(local)
    return None

def verify_with_exiftool(
    pdf_path: Path,
    expected_document_id: str,
    expected_instance_id: str,
) -> bool:
    """If ExifTool is available, make sure it sees the XMP we just wrote."""
    tool = find_exiftool()
    if tool is None:
        print("[SKIP] ExifTool no disponible; verificacion externa omitida.")
        return False

    result = subprocess.run(
        [tool, "-G1", "-s", "-XMP:All", str(pdf_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(f"ExifTool fallo: {result.stderr.strip()}")

    out = result.stdout

    # Grupos que deben aparecer (con -s el prefijo va entre corchetes).
    for group in ("[XMP-dc]", "[XMP-xmpMM]", "[XMP-xmpRights]"):
        if group not in out:
            raise RuntimeError(
                f"ExifTool no detecta {group}. "
                "Revisar build_xmp_packet() / embed_xmp_packet()."
            )

    # Valores exactos que deben sobrevivir el round-trip.
    for label, value in (
        ("dc:identifier", DOC_IDENTIFIER),
        ("xmpMM:DocumentID", expected_document_id),
        ("xmpMM:InstanceID", expected_instance_id),
        ("xmpRights:WebStatement", LICENSE_URL),
    ):
        if value not in out:
            raise RuntimeError(f"ExifTool no ve el valor de {label}: {value!r}.")

    print("[OK] ExifTool detecta el XMP correctamente.")
    return True


# =============================================================================
# Main
# =============================================================================
def embed_metadata(input_path: Path, output_path: Path) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"No existe el PDF de entrada: {input_path.resolve()}")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("El archivo de salida no puede ser el mismo que el de entrada.")

    reader = PdfReader(str(input_path))
    if reader.is_encrypted:
        raise RuntimeError(
            "El PDF de entrada esta cifrado. Desbloquear de forma autorizada antes."
        )

    src_meta = reader.metadata
    now = datetime.now(timezone.utc)

    src_creation = src_meta.creation_date if src_meta is not None else None
    if src_creation is None:
        create_date = now
        print("[AVISO] El PDF original no contiene /CreationDate; se usa la fecha actual.")
    else:
        create_date = ensure_timezone(src_creation)

    creator_tool = (
        str(src_meta.creator).strip()
        if src_meta is not None and src_meta.creator
        else "Unknown source application"
    )

    # --- Authentication identifiers -------------------------------------
    # DocumentID is deterministic from DOC_IDENTIFIER, so it survives revisions.
    # InstanceID is a fresh UUID for every generated file.
    document_uuid = uuid5(NAMESPACE_URL, f"urn:{DOC_IDENTIFIER}")
    xmp_document_id = f"uuid:{document_uuid}"
    xmp_instance_id = f"uuid:{uuid4()}"

    # --- Build output ----------------------------------------------------
    writer = PdfWriter()
    writer.append(reader)

    packet = build_xmp_packet(
        creator_tool=creator_tool,
        create_date=create_date,
        modify_date=now,
        document_id=xmp_document_id,
        instance_id=xmp_instance_id,
    )
    embed_xmp_packet(writer, packet)

    writer.add_metadata(
        {
            "/Title": DOC_TITLE,
            "/Author": DOC_AUTHOR,
            "/Subject": DOC_SUBJECT,
            "/Keywords": ", ".join(DOC_KEYWORDS),
            "/Creator": creator_tool,
            "/Producer": DOC_PRODUCER,
            "/Copyright": COPYRIGHT_NOTICE,
            "/License": LICENSE_URL,
            "/DocumentID": DOC_IDENTIFIER,
            "/Revision": DOC_REVISION,
            "/Status": DOC_STATUS,
            "/CreationDate": format_pdf_date(create_date),
            "/ModDate": format_pdf_date(now),
        }
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("wb") as f:
        writer.write(f)

    # --- Verification ----------------------------------------------------
    check = PdfReader(str(output_path))
    if check.is_encrypted:
        raise RuntimeError("El PDF resultante esta cifrado inesperadamente.")
    if len(check.pages) != len(reader.pages):
        raise RuntimeError("La cantidad de paginas cambio durante el procesamiento.")

    verify_xmp_stream_shape(output_path)
    verify_xmp_fields(output_path, xmp_document_id, xmp_instance_id)
    verify_info_fields(output_path)

    print(f"[OK] PDF generado: {output_path.resolve()}")
    print(f"[OK] Paginas conservadas: {len(check.pages)}")
    print(f"[OK] XMP DocumentID estable: {xmp_document_id}")
    print(f"[OK] XMP InstanceID de esta edicion: {xmp_instance_id}")
    print(f"[OK] Revision: {DOC_REVISION} - {DOC_STATUS}")

    # External, independent check (does not raise if ExifTool is missing).
    verify_with_exiftool(output_path, xmp_document_id, xmp_instance_id)


if __name__ == "__main__":
    try:
        embed_metadata(INPUT_PDF, OUTPUT_PDF)
    except Exception as error:
        print(f"[ERROR] {error}")
        raise