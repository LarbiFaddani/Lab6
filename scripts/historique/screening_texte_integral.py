#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LAB 6 -- Extraction des PDF et aide au screening integral d'une SLR Blockchain + FL.

Fonctionne sur Windows/macOS/Linux. Exporte CSV UTF-8 BOM ouvrables dans Excel.
Ne cree JAMAIS de decision humaine artificielle, ni d'exclusion E7 automatique.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    sys.exit("PyMuPDF absent. Installer avec : python -m pip install pymupdf")

FL_RX = re.compile(r"\bfederated[\s-]+(?:machine[\s-]+)?learning\b|\bfedavg\b|\bfedprox\b|\bfederated[\s-]+training\b", re.I)
BC_RX = re.compile(r"\bblock[\s-]?chain\b|\bdistributed[\s-]+ledger\b|\bsmart[\s-]+contracts?\b|\bhyperledger\b|\bethereum\b", re.I)
TRUST_RX = re.compile(r"\bprivac\w*\b|\bsecur\w*\b|\btrust\w*\b|\bconfidential\w*\b|\bverif\w*\b|\baudit\w*\b|\bintegrity\b|\battack\w*\b|\brobust\w*\b|\bzero[\s-]+knowledge\b|\bencrypt\w*\b", re.I)
EVAL_RX = re.compile(r"\bexperiment\w*\b|\bevaluat\w*\b|\bsimulat\w*\b|\bbenchmark\w*\b|\bprototype\b|\btestbed\b|\bdatasets?\b|\bproof[\s-]+of[\s-]+concept\b", re.I)
REVIEW_RX = re.compile(r"\bsystematic[\s-]+(?:literature[\s-]+)?review\b|\bsurvey\b|\ba[\s-]+comprehensive[\s-]+review\b|\ba[\s-]+review[\s-]+of\b", re.I)
FL_BC_NEAR_RX = re.compile(r"\bblock[\s-]?chain\b.{0,160}\bfederated[\s-]+(?:machine[\s-]+)?learning\b|\bfederated[\s-]+(?:machine[\s-]+)?learning\b.{0,160}\bblock[\s-]?chain\b", re.I | re.S)
STOP = set("a an the on of in and with using for based enhanced via to from towards new secure privacy preserving federated blockchain learning systems system framework approach a study".split())
FAIL_WORDS = ("non trouvé", "introuvable", "inaccessible", "échoué", "échec", "paywall", "not found", "unavailable", "no access", "refus", "non accessible")

FOLLOW_FIELDS = [
    "ID", "Titre", "Année", "Source", "DOI", "Lien_DOI", "Proposition_automatique", "Decision_finale",
    "Fichier_PDF", "Statut_PDF", "Pages", "Caractères", "Correspondance_titre", "FL_indice",
    "Blockchain_indice", "Securite_privacy_indice", "Evaluation_indice", "Revue_possible",
    "Rapprochement_Blockchain_FL", "Priorite_lecture", "Commentaire_automatique", "Chemin_texte_extrait",
    "Date_tentative_1", "Canal_tentative_1", "Resultat_tentative_1", "Date_tentative_2", "Canal_tentative_2", "Resultat_tentative_2",
    "E7_a_evaluer", "Décision_humaine_Texte", "Motif_final", "Justification_humaine", "Date_validation"
]
SCREEN_FIELDS = ["ID", "Titre", "DOI", "Fichier_PDF", "Pages", "Caractères", "Correspondance_titre",
                 "FL_indice", "Blockchain_indice", "Securite_privacy_indice", "Evaluation_indice",
                 "Revue_possible", "Rapprochement_Blockchain_FL", "Priorite_lecture", "Commentaire_automatique",
                 "Décision_humaine_Texte", "Motif_final", "Justification_humaine", "Date_validation", "Chemin_texte_extrait"]
ISSUE_FIELDS = ["Fichier_PDF", "ID", "Probleme", "Detail"]
PRESERVE = ["Décision_humaine_Texte", "Motif_final", "Justification_humaine", "Date_validation",
            "Date_tentative_1", "Canal_tentative_1", "Resultat_tentative_1",
            "Date_tentative_2", "Canal_tentative_2", "Resultat_tentative_2"]


def read_csv(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], fields: list[str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def get_text(pdf: Path):
    pages = 0
    with fitz.open(pdf) as doc:
        if doc.needs_pass:
            raise ValueError("PDF protege par mot de passe")
        pages = doc.page_count
        text_parts = []
        for pg in doc:
            text_parts.append(pg.get_text("text", sort=True))
    return pages, "\n\n".join(text_parts)


def snippet(rx: re.Pattern, text: str, radius: int = 85) -> str:
    match = rx.search(text)
    if not match:
        return ""
    a, b = max(0, match.start()-radius), min(len(text), match.end()+radius)
    return re.sub(r"\s+", " ", text[a:b]).strip()[:260]


def title_overlap(title: str, text: str) -> str:
    terms = [w for w in re.findall(r"[a-z]{4,}", title.lower()) if w not in STOP]
    if not terms:
        return "Indetermine"
    first_pages = text[:18000].lower()
    hits = sum(1 for w in set(terms) if w in first_pages)
    score = hits / max(len(set(terms)),1)
    if score < 0.30:
        return f"Faible ({score:.0%}) - verifier le bon PDF"
    return f"Plausible ({score:.0%})"


def evidence(text: str, title: str) -> dict:
    # Un indice lexical n'est pas une décision de screening.
    flags = {
        "FL_indice": "Oui" if FL_RX.search(text) else "Non repere",
        "Blockchain_indice": "Oui" if BC_RX.search(text) else "Non repere",
        "Securite_privacy_indice": "Oui" if TRUST_RX.search(text) else "Non repere",
        "Evaluation_indice": "Oui" if EVAL_RX.search(text) else "Non repere",
        "Revue_possible": "Oui - a verifier" if REVIEW_RX.search(title) else "Non identifiee dans le titre",
        "Rapprochement_Blockchain_FL": "Oui - indice lexical" if FL_BC_NEAR_RX.search(text[:50000]) else "Non confirme",
        "Correspondance_titre": title_overlap(title, text),
    }
    if len(text.strip()) < 700:
        priority = "Extraction faible / OCR ou PDF incomplet"
    elif flags["Correspondance_titre"].startswith("Faible"):
        priority = "Verifier correspondance PDF-ID"
    elif flags["Revue_possible"].startswith("Oui"):
        priority = "Verifier etude secondaire"
    elif all(flags[k] == "Oui" for k in ("FL_indice", "Blockchain_indice", "Securite_privacy_indice", "Evaluation_indice")):
        priority = "Lire en priorite - signaux concordants"
    else:
        priority = "Incertain - lecture humaine requise"
    excerpts = []
    for label, rx in (("FL", FL_RX), ("Blockchain",BC_RX),("Confiance",TRUST_RX),("Evaluation",EVAL_RX)):
        s = snippet(rx, text[:60000], radius=45)
        if s:
            excerpts.append(f"{label}: {s}")
    flags["Priorite_lecture"] = priority
    flags["Commentaire_automatique"] = " | ".join(excerpts)[:1100]
    return flags


def attempts_failed(row: dict) -> bool:
    """E7 seulement signalé comme possible, jamais appliqué automatiquement."""
    checks = []
    for i in (1,2):
        date = row.get(f"Date_tentative_{i}","").strip()
        canal = row.get(f"Canal_tentative_{i}","").strip()
        result = row.get(f"Resultat_tentative_{i}","").lower().strip()
        checks.append(bool(date and canal and result and any(w in result for w in FAIL_WORDS)))
    return all(checks)


def pdf_map(folder: Path, id_list: list[str], mapping: Path | None, issues: list[dict]) -> dict[str,list[Path]]:
    by_id: dict[str,list[Path]] = defaultdict(list)
    pdfs = sorted(folder.glob("*.pdf")) if folder.exists() else []
    allowed = set(id_list)
    maps = {}
    if mapping and mapping.is_file():
        for r in read_csv(mapping):
            id_, name = r.get("ID", "").strip(), r.get("Nom_fichier", "").strip()
            if not id_ or not name:
                continue
            if id_ not in allowed:
                issues.append({"Fichier_PDF":name,"ID":id_,"Probleme":"ID absent des candidats","Detail":"mapping_pdfs.csv"})
            else:
                maps[Path(name).name.lower()] = id_
    matcher = re.compile(r"^([A-Z]{2,5}-\d{3,8})(?=$|[-_ .])", re.I)
    for pdf in pdfs:
        name = pdf.name.lower()
        ident = maps.get(name)
        if not ident:
            m = matcher.match(pdf.stem)
            if m and m.group(1).upper() in allowed:
                ident = m.group(1).upper()
        if ident:
            by_id[ident].append(pdf)
        else:
            issues.append({"Fichier_PDF":pdf.name,"ID":"", "Probleme":"Fichier non associe", "Detail":"Renommer en ID.pdf ou renseigner mapping_pdfs.csv"})
    return by_id


def process(candidates: Path, pdfs: Path, out: Path, mapping: Path | None = None) -> dict:
    rows = read_csv(candidates)
    if not rows or "ID" not in rows[0]:
        raise ValueError("Le fichier candidats CSV ne comporte pas de colonne ID valide")
    ids = [r["ID"].strip() for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Identifiants dupliques : verifier le fichier candidats")
    out.mkdir(parents=True,exist_ok=True)
    output_follow = out / "suivi_recuperation_et_screening.csv"
    old = {}
    if output_follow.exists():
        for r in read_csv(output_follow):
            old[r.get("ID", "")] = r
        # Sauvegarde du suivi existant avant reconstruction.
        backup = out / "sauvegardes"
        backup.mkdir(exist_ok=True)
        suffix = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        shutil.copy2(output_follow, backup / f"suivi_{suffix}.csv")
    issues = []
    by_id = pdf_map(pdfs, ids, mapping, issues)
    text_dir = out / "textes_extraits"
    text_dir.mkdir(exist_ok=True)
    follow = []
    screened = []
    counters = Counter()
    for row in rows:
        ident = row["ID"].strip()
        item = {k: row.get(k, "") for k in FOLLOW_FIELDS}
        item["Proposition_automatique"] = row.get("Proposition_automatique", "")
        prev = old.get(ident,{})
        for key in PRESERVE:
            if prev.get(key, "").strip():
                item[key] = prev[key]
        matches = by_id.get(ident,[])
        if len(matches)>1:
            item["Statut_PDF"]="Conflit - plusieurs PDF"
            item["Priorite_lecture"]="Verifier les doublons PDF"
            issues.append({"Fichier_PDF":"; ".join(f.name for f in matches),"ID":ident,
                           "Probleme":"Plusieurs PDF pour le meme ID", "Detail":"Resoudre le conflit manuellement"})
            counters["conflit"] += 1
        elif not matches:
            item["Statut_PDF"] = "PDF absent - recherche a poursuivre"
            item["Priorite_lecture"] = "Recherche PDF / DOI"
            if attempts_failed(item):
                item["E7_a_evaluer"]="Oui - 2 echecs documentes (validation humaine requise)"
                counters["E7_potentiel"] += 1
            counters["absent"] += 1
        else:
            pdf = matches[0]
            item["Fichier_PDF"] = pdf.name
            try:
                pages, text = get_text(pdf)
                item["Pages"] = str(pages)
                item["Caractères"] = str(len(text.strip()))
                counters["pdf_lus"] += 1
                txt_name = f"{ident}.txt"
                (text_dir / txt_name).write_text(text,encoding="utf-8")
                item["Chemin_texte_extrait"] = str(Path("textes_extraits") / txt_name)
                item.update(evidence(text,row.get("Titre", "")))
                if len(text.strip()) < 700:
                    item["Statut_PDF"]="Texte trop court - controle manuel / OCR"
                    counters["OCR"] += 1
                else:
                    item["Statut_PDF"]="Texte extrait - lecture humaine requise"
                    counters["extrait"] += 1
                screened.append({k:item.get(k,"") for k in SCREEN_FIELDS})
            except Exception as exc:
                item["Statut_PDF"]="PDF non exploitable - controle manuel"
                item["Priorite_lecture"]="Erreur de lecture PDF"
                issues.append({"Fichier_PDF":pdf.name,"ID":ident,"Probleme":"Erreur extraction", "Detail":f"{type(exc).__name__}: {str(exc)[:400]}"})
                counters["erreur"] += 1
        follow.append(item)
    write_csv(output_follow,follow,FOLLOW_FIELDS)
    write_csv(out / "screening_texte_integral.csv",screened,SCREEN_FIELDS)
    write_csv(out / "anomalies_pdfs.csv",issues,ISSUE_FIELDS)
    counts = {
      "source_candidates": str(candidates),"dossier_pdf":str(pdfs),
      "candidats_provisoires":len(rows),"pdf_trouves":sum(len(x) for x in by_id.values()),
      "textes_extraits_lisibles":counters["extrait"],
      "textes_trop_courts_OCR":counters["OCR"],
      "pdf_erreurs":counters["erreur"], "pdf_conflits":counters["conflit"],
      "documents_sans_pdf":counters["absent"],"E7_a_examiner":counters["E7_potentiel"],
      "lignes_screening_integral":len(screened),
      "decisions_humaines_integrales":sum(1 for r in follow if r.get("Décision_humaine_Texte","").strip() in ("Inclure","Exclure","Incertain")),
      "exclusions_E7_finales_attribuees_par_script":0,
      "statut_scientifique":"Prescreening documentaire ; validation humaine requise"
    }
    (out / "bilan.json").write_text(json.dumps(counts,ensure_ascii=False,indent=2),encoding="utf-8")
    print("=== LAB 6 - SCREENING INTEGRAL (aide documentaire) ===")
    for k,v in counts.items():
        print(f"{k}: {v}")
    print("\nSorties:", output_follow, out / "screening_texte_integral.csv", out / "anomalies_pdfs.csv",sep="\n  ")
    return counts


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Extraction des PDF pour une SLR Blockchain / FL")
    parser.add_argument("--candidats",type=Path,default=root/"candidats_provisoires_5218.csv")
    parser.add_argument("--pdfs",type=Path,default=root/"pdfs")
    parser.add_argument("--sortie",type=Path,default=root/"sorties")
    parser.add_argument("--mapping",type=Path,default=root/"mapping_pdfs.csv")
    args=parser.parse_args()
    process(args.candidats,args.pdfs,args.sortie,args.mapping)

if __name__=="__main__":
    main()
