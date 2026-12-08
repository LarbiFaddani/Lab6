"""Extraction des PDF locaux avec PyMuPDF, sans automatiser l'éligibilité."""
from __future__ import annotations
from pathlib import Path


def extract_folder(pdf_dir: Path, output_dir: Path) -> list[dict]:
    try:
        import fitz  # PyMuPDF, installation facultative pour audit/CI
    except ImportError as exc:
        raise RuntimeError("Installer l'option PDF : pip install -r requirements.txt") from exc
    if not pdf_dir.exists():
        raise FileNotFoundError(f"Dossier PDF introuvable : {pdf_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    for pdf in sorted(pdf_dir.glob("*.pdf")):
        item = {"ID": pdf.stem, "PDF": pdf.name, "Pages": "", "Caracteres": "", "Statut": "", "Erreur": ""}
        try:
            with fitz.open(pdf) as doc:
                if doc.needs_pass:
                    raise ValueError("PDF protégé par mot de passe")
                item["Pages"] = str(len(doc))
                full_text = "\n\n".join(page.get_text("text") for page in doc)
            (output_dir / f"{pdf.stem}.txt").write_text(full_text, encoding="utf-8")
            item["Caracteres"] = str(len(full_text))
            item["Statut"] = "Extrait"
        except Exception as exc:
            item["Statut"] = "Erreur"
            item["Erreur"] = f"{type(exc).__name__}: {exc}"
        rows.append(item)
    return rows
