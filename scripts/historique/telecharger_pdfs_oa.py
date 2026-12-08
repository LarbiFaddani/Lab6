#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LAB 6 : Recherche et téléchargement autorisés de PDF librement accessibles.

Entrée : selection_1672.csv (ID, Titre, DOI, ...).
Sources : OpenAlex et, si une adresse e-mail est fournie, Unpaywall.
Aucun contournement d'accès, aucun E7 automatique, aucune décision humaine inventée.
Reprise sans perte : suivi CSV + journal append-only, fichiers validés avec PyMuPDF.
"""
from __future__ import annotations
import argparse
import csv
import datetime as dt
import hashlib
import ipaddress
import json
import os
import re
import shutil
import sys
import time
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import quote, urlparse

try:
    import requests
except ImportError:
    sys.exit("Bibliothèque manquante : python -m pip install requests pymupdf")
try:
    import fitz
except ImportError:
    sys.exit("Bibliothèque manquante : python -m pip install requests pymupdf")

TRACK_COLS = [
    "ID", "Titre", "Année", "Source", "DOI", "URL_DOI", "Origine_selection",
    "Statut_automatique", "Date_recherche", "Source_PDF", "URL_PDF",
    "Nom_PDF", "Nombre_pages", "Texte_caracteres", "Concordance_titre",
    "SHA256", "OpenAlex_resultat", "Unpaywall_resultat", "Lien_consultation_oa", "Derniere_erreur",
    "Tentative_1_date", "Tentative_1_source", "Tentative_1_resultat",
    "Tentative_2_date", "Tentative_2_source", "Tentative_2_resultat",
    "Decision_humaine_texte", "Motif_final_humain", "Commentaire_humain", "Date_validation_humaine",
]
LOG_COLS = ["Date_heure", "ID", "Type_action", "Source", "URL", "Résultat", "Code_HTTP", "Détail"]
PERSON_COLS = ["Tentative_1_date", "Tentative_1_source", "Tentative_1_resultat", "Tentative_2_date",
               "Tentative_2_source", "Tentative_2_resultat", "Decision_humaine_texte",
               "Motif_final_humain", "Commentaire_humain", "Date_validation_humaine"]
TERMINAL = {"PDF téléchargé", "PDF déjà présent", "DOI absent"}
USER_AGENT = "LAB6-ScientificSLR-OA-PDF-Retriever/1.0 (academic research; respect robots and licensing)"


def csv_read(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def csv_save(path, rows, cols):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def log_event(path, ident, action, source, url, result, http_code="", detail=""):
    exists = path.exists() and path.stat().st_size > 0
    with path.open("a", encoding="utf-8-sig" if not exists else "utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LOG_COLS)
        if not exists:
            w.writeheader()
        w.writerow({"Date_heure": dt.datetime.now().isoformat(timespec="seconds"), "ID": ident,
                    "Type_action": action, "Source": source, "URL": url, "Résultat": result,
                    "Code_HTTP": http_code, "Détail": str(detail)[:600]})


def normalize_doi(s):
    s = str(s or "").strip().replace("https://doi.org/", "").replace("http://dx.doi.org/", "")
    s = re.sub(r"^(?i:doi:)\s*", "", s)
    return s.strip()


def safe_public_url(url):
    if not isinstance(url, str) or not url:
        return False
    p = urlparse(url)
    if p.scheme not in ("https", "http") or not p.hostname or p.username or p.password:
        return False
    hostname = p.hostname.lower().strip(".")
    if hostname in ("localhost",) or hostname.endswith((".local", ".internal", ".localhost")):
        return False
    try:
        ip = ipaddress.ip_address(hostname)
        if not ip.is_global:
            return False
    except ValueError:
        pass
    return True


def sanitize(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()).strip()


def overlap(a, b):
    words = set(re.findall(r"[a-z]{4,}", sanitize(a))) - {"with", "this", "from", "using", "based", "that", "your", "through", "study"}
    return round(100 * sum(word in sanitize(b[:20000]) for word in words)/max(1, len(words)))


def check_pdf(path, title=""):
    with open(path, "rb") as f:
        if not f.read(2048).lstrip(b"\xef\xbb\xbf\n\r\t ").startswith(b"%PDF-"):
            raise ValueError("Le fichier téléchargé n'est pas un PDF")
    with fitz.open(path) as d:
        if d.needs_pass or d.page_count <= 0:
            raise ValueError("PDF chiffré ou sans page")
        parts = []
        for p in d:
            parts.append(p.get_text("text", sort=True))
        fulltext = "\n\n".join(parts)
        pages = d.page_count
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    return {"Nombre_pages": str(pages), "Texte_caracteres": str(len(fulltext.strip())),
            "Concordance_titre": str(overlap(title, fulltext)), "SHA256": sha}, fulltext


def query_json(session, url, params, retries=2, timeout=20):
    last = None
    for attempt in range(retries+1):
        try:
            r = session.get(url, params=params, timeout=timeout)
            if r.status_code == 404:
                return None, 404, "Notice non trouvée"
            if r.status_code == 429 or 500 <= r.status_code < 600:
                delay = min(14, 2 ** attempt + 1)
                last = f"HTTP {r.status_code}"
                if attempt < retries:
                    time.sleep(delay)
                    continue
                return None, r.status_code, last
            r.raise_for_status()
            return r.json(), r.status_code, "OK"
        except (requests.RequestException, ValueError) as e:
            last = f"{type(e).__name__}: {str(e)[:160]}"
            if attempt < retries:
                time.sleep(min(10, 2**attempt))
                continue
    return None, "", last or "Erreur réseau"


def oa_locations(data, source):
    all_locations = []
    if not data or not isinstance(data, dict):
        return []
    if source == "OpenAlex":
        entries = [data.get("best_oa_location"), *(data.get("locations") or [])]
        for loc in entries:
            if not loc or not loc.get("is_oa"):
                continue
            url = loc.get("pdf_url")
            if url and safe_public_url(url):
                all_locations.append((source, url))
    elif source == "Unpaywall":
        entries = [data.get("best_oa_location"), *(data.get("oa_locations") or [])]
        for loc in entries:
            if not loc:
                continue
            url = loc.get("url_for_pdf")
            if url and safe_public_url(url):
                all_locations.append((source, url))
    seen = set()
    return [(src, u) for src,u in all_locations if not (u in seen or seen.add(u))]


def download_pdf(session, url, target, title, size_limit=50_000_000):
    """Telecharge un seul PDF via URL OA publique; valide entête et lisibilite."""
    if not safe_public_url(url):
        return False, "", "URL externe refusée (protocole ou hôte dangereux)", None
    tmp = target.with_suffix(".part")
    try:
        with session.get(url, stream=True, timeout=(12, 50), allow_redirects=True) as r:
            if not safe_public_url(r.url):
                return False, r.status_code, "Redirection vers une URL interdite", None
            code = r.status_code
            if code != 200:
                return False, code, f"HTTP {code}", None
            content_length = int(r.headers.get("content-length") or 0)
            if content_length > size_limit:
                return False, code, "PDF trop volumineux selon Content-Length", None
            total = 0
            with tmp.open("wb") as f:
                for chunk in r.iter_content(chunk_size=65536):
                    if not chunk:
                        continue
                    total += len(chunk)
                    if total > size_limit:
                        raise ValueError("Taille PDF > limite")
                    f.write(chunk)
        meta, text = check_pdf(tmp, title)
        os.replace(tmp, target)
        return True, 200, "PDF valide", (meta, text)
    except (requests.RequestException, ValueError, RuntimeError, OSError) as e:
        return False, "", f"{type(e).__name__}: {str(e)[:180]}", None
    finally:
        tmp.unlink(missing_ok=True)


def create_table(source_rows, existing_rows):
    exist = {r.get("ID", ""): r for r in existing_rows}
    built = []
    for input_row in source_rows:
        r = {c: "" for c in TRACK_COLS}
        for k in ("ID", "Titre", "Année", "Source", "DOI", "URL_DOI", "Origine_selection"):
            r[k] = (input_row.get(k) or "").strip()
        r["DOI"] = normalize_doi(r["DOI"])
        r["Statut_automatique"] = "Non traité"
        old = exist.get(r["ID"], {})
        for k in TRACK_COLS:
            if k not in {"ID", "Titre", "Année", "Source", "DOI", "URL_DOI", "Origine_selection"} and old.get(k, ""):
                r[k] = old[k]
        built.append(r)
    return built


def execute(args, session=None):
    base = Path(__file__).resolve().parents[1]
    data = Path(args.candidats or (base / "selection_1672.csv"))
    out = Path(args.sortie or (base / "sorties"))
    folder = Path(args.pdfs or (base / "pdfs"))
    out.mkdir(parents=True, exist_ok=True)
    folder.mkdir(parents=True, exist_ok=True)
    extracted = out / "textes_extraits"
    extracted.mkdir(exist_ok=True)
    table_file = out / "suivi_recherche_oa_1672.csv"
    log_file = out / "journal_tentatives_oa.csv"
    source_rows = csv_read(data)
    if not source_rows or "ID" not in source_rows[0] or "DOI" not in source_rows[0]:
        raise ValueError("Le CSV d'entrée doit contenir ID et DOI")
    if len(set(r["ID"] for r in source_rows)) != len(source_rows):
        raise ValueError("IDs répétés : vérifier la sélection")
    previous = csv_read(table_file) if table_file.exists() else []
    rows = create_table(source_rows, previous)
    csv_save(table_file, rows, TRACK_COLS)
    if not log_file.exists():
        csv_save(log_file, [], LOG_COLS)
    if args.initialiser:
        sans_doi = [r for r in rows if not r["DOI"]]
        csv_save(out / "DOI_manquants_a_completer.csv", sans_doi, TRACK_COLS)
        print(f"Initialisation sans réseau : {len(rows)} lignes dans {table_file}")
        return {"Candidats": len(rows), "PDF": 0, "Mode": "initialiser"}
    session = session or requests.Session()
    session.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json, application/pdf, */*"})
    index = {row["ID"]: row for row in rows}
    candidates = [index[r["ID"]] for r in source_rows]
    done = Counter()
    attempted = 0
    for record in candidates:
        if args.limite and attempted >= args.limite:
            break
        ident, doi, title = record["ID"], record["DOI"], record["Titre"]
        target = folder / f"{ident}.pdf"
        if target.exists():
            try:
                meta, fulltext = check_pdf(target, title)
                record.update(meta)
                record.update({"Statut_automatique": "PDF déjà présent", "Nom_PDF": target.name})
                if int(meta["Concordance_titre"]) < 25:
                    record["Statut_automatique"] = "PDF déjà présent — vérifier association titre"
                if int(meta["Texte_caracteres"]) < 700:
                    record["Statut_automatique"] = "PDF déjà présent — texte court / OCR"
                (extracted / f"{ident}.txt").write_text(fulltext, encoding="utf-8")
                done["PDF présent"] += 1
                continue
            except Exception as e:
                record["Derniere_erreur"] = f"PDF local invalide : {e}"
                record["Statut_automatique"] = "PDF local à vérifier"
                done["PDF local invalide"] += 1
                # Ne jamais écraser les PDF existants, même invalides.
                continue
        if not args.reessayer and record["Statut_automatique"] != "Non traité":
            done["Déjà examiné"] += 1
            continue
        attempted += 1
        record["Date_recherche"] = dt.datetime.now().date().isoformat()
        record["Derniere_erreur"] = ""
        if not doi:
            record["Statut_automatique"] = "DOI absent - recherche manuelle"
            record["OpenAlex_resultat"] = "Non interrogé : DOI absent"
            done["DOI absent"] += 1
            csv_save(table_file, rows, TRACK_COLS)
            continue
        links = []
        endpoint = "https://api.openalex.org/works/https://doi.org/" + quote(doi, safe="/")
        params = {"api_key": args.api_key} if args.api_key else {}
        oa, status, info = query_json(session, endpoint, params)
        log_event(log_file, ident, "Recherche métadonnées", "OpenAlex", endpoint, info, status)
        record["OpenAlex_resultat"] = f"{info}; oa_locations={len(oa_locations(oa, 'OpenAlex'))}"
        if oa:
            best = oa.get("best_oa_location") or {}
            record["Lien_consultation_oa"] = best.get("landing_page_url") or ""
        if oa and normalize_doi(oa.get("doi", "")).lower() not in ("", doi.lower()):
            record["OpenAlex_resultat"] += " — DOI retourné différent, non utilisé"
        else:
            links.extend(oa_locations(oa, "OpenAlex"))
        outcome = False
        attempts = 0
        for provider, url in links:
            attempts += 1
            ok, status, info, content = download_pdf(session, url, target, title)
            log_event(log_file, ident, "Téléchargement PDF", provider, url, "Succès" if ok else "Échec", status, info)
            if ok:
                meta, fulltext = content
                record.update(meta)
                record.update({"Statut_automatique": "PDF téléchargé", "Source_PDF": provider,
                               "URL_PDF": url, "Nom_PDF": target.name, "Derniere_erreur": ""})
                (extracted / f"{ident}.txt").write_text(fulltext, encoding="utf-8")
                if int(meta["Concordance_titre"]) < 25:
                    record["Statut_automatique"] = "PDF téléchargé — vérifier association titre"
                if int(meta["Texte_caracteres"]) < 700:
                    record["Statut_automatique"] = "PDF téléchargé — texte court / OCR"
                outcome = True
                done["PDF téléchargé"] += 1
                break
            record["Derniere_erreur"] = info
        if not outcome and args.email:
            endpoint = "https://api.unpaywall.org/v2/" + quote(doi, safe="/")
            up, status, info = query_json(session, endpoint, {"email": args.email})
            log_event(log_file, ident, "Recherche métadonnées", "Unpaywall", endpoint, info, status)
            up_links = oa_locations(up, "Unpaywall")
            record["Unpaywall_resultat"] = f"{info}; oa_locations={len(up_links)}"
            if not record["Lien_consultation_oa"] and up:
                best = up.get("best_oa_location") or {}
                record["Lien_consultation_oa"] = best.get("url_for_landing_page") or ""
            used = {u for _, u in links}
            for provider, url in up_links:
                if url in used:
                    continue
                attempts += 1
                ok, status, info, content = download_pdf(session, url, target, title)
                log_event(log_file, ident, "Téléchargement PDF", provider, url, "Succès" if ok else "Échec", status, info)
                if ok:
                    meta, fulltext = content
                    record.update(meta)
                    record.update({"Statut_automatique": "PDF téléchargé", "Source_PDF": provider,
                                   "URL_PDF": url, "Nom_PDF": target.name, "Derniere_erreur": ""})
                    (extracted / f"{ident}.txt").write_text(fulltext, encoding="utf-8")
                    if int(meta["Concordance_titre"]) < 25:
                        record["Statut_automatique"] = "PDF téléchargé — vérifier association titre"
                    if int(meta["Texte_caracteres"]) < 700:
                        record["Statut_automatique"] = "PDF téléchargé — texte court / OCR"
                    outcome = True
                    done["PDF téléchargé"] += 1
                    break
                record["Derniere_erreur"] = info
        if not outcome:
            if oa is None and info != "Notice non trouvée":
                record["Statut_automatique"] = "Recherche OA incomplète / erreur API"
            elif attempts:
                record["Statut_automatique"] = "PDF OA signalé mais téléchargement échoué"
            else:
                record["Statut_automatique"] = "Pas de PDF OA identifié — recherche manuelle"
            done["PDF non récupéré"] += 1
        csv_save(table_file, rows, TRACK_COLS)
        if args.delai:
            time.sleep(args.delai)
        if attempted % 20 == 0 or (args.limite and attempted == args.limite):
            print(f"Traitements nouveaux : {attempted} | PDF récupérés : {done['PDF téléchargé']} | dernier ID : {ident}", flush=True)
    csv_save(table_file, rows, TRACK_COLS)
    csv_save(out / "PDF_recuperes.csv", [r for r in rows if (folder / f"{r['ID']}.pdf").exists()], TRACK_COLS)
    csv_save(out / "PDF_recherche_manuelle.csv", [r for r in rows if not (folder / f"{r['ID']}.pdf").exists()], TRACK_COLS)
    csv_save(out / "DOI_manquants_a_completer.csv", [r for r in rows if not r["DOI"]], TRACK_COLS)
    stats = Counter(r["Statut_automatique"] for r in rows)
    summary = {"date": dt.datetime.now().isoformat(timespec="seconds"),
               "candidats": len(rows), "DOI_present": sum(bool(r["DOI"]) for r in rows),
               "PDF_disponibles": sum((folder / f"{r['ID']}.pdf").exists() for r in rows),
               "nouvelles_recherches_cette_execution": attempted,
               "statuts": dict(stats),
               "E7_automatiques": 0, "decisions_inclusion_automatiques": 0,
               "note": "Aucun PDF non retrouvé n'est exclu; vérifier manuellement et documenter deux tentatives pour E7."}
    (out / "bilan_recherche_oa.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("=== LAB 6 : recherche de PDF ouverts ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print("Dossier PDF :", folder)
    print("Journal :", log_file)
    print("Suivi :", table_file)
    return summary


def main():
    root = Path(__file__).resolve().parents[1]
    p = argparse.ArgumentParser(description="Recherche automatique de PDF legalement en accès ouvert (OpenAlex / Unpaywall)")
    p.add_argument("--candidats", type=Path, default=root / "selection_1672.csv")
    p.add_argument("--pdfs", type=Path, default=root / "pdfs")
    p.add_argument("--sortie", type=Path, default=root / "sorties")
    p.add_argument("--limite", type=int, default=0, help="Nombre maximal de nouvelles notices à traiter (0 = toutes)")
    p.add_argument("--delai", type=float, default=0.5, help="Pause entre notices, en secondes")
    p.add_argument("--api-key", default="", help="Clé OpenAlex facultative")
    p.add_argument("--email", default="", help="E-mail nécessaire seulement pour activer Unpaywall")
    p.add_argument("--reessayer", action="store_true", help="Relancer les notices déjà recherchées sans PDF")
    p.add_argument("--initialiser", action="store_true", help="Créer seulement le CSV de suivi, sans recherche Internet")
    args = p.parse_args()
    if args.limite < 0 or args.delai < 0:
        p.error("--limite et --delai ne peuvent pas être négatifs")
    execute(args)


if __name__ == "__main__":
    main()
