import io
import re
import pandas as pd
import numpy as np


def analyze_dataframe(df: pd.DataFrame, filename: str) -> dict:
    total_rows = len(df)
    if total_rows == 0:
        return {
            "filename": filename,
            "trust_score": 0,
            "verdict": "NON FIABLE",
            "summary": {"total_rows": 0, "valid_rows": 0, "error_rows": 0},
            "impact_analysis": None,
            "decision_trace": [
                {
                    "rule": "Fichier non vide",
                    "status": "FAILED",
                    "penalty": -100,
                    "details": "Le fichier importe ne contient aucune ligne de donnees.",
                }
            ],
            "error_breakdown": [],
            "rows": [],
            "cleaned_csv": "",
        }

    # Remplacer les chaines vides ou espaces par NaN pour detection uniforme
    df_clean = df.replace(r"^\s*$", np.nan, regex=True)

    # Stockage des erreurs ligne par ligne
    row_errors = {i: [] for i in range(total_rows)}
    error_counts = {
        "Doublons": 0,
        "Valeurs vides": 0,
        "Valeurs negatives": 0,
        "Incoherences dates": 0,
        "Formats invalides": 0,
        "Valeurs aberrantes": 0,
    }
    decision_trace = []
    score = 100

    # --- REGLE 1 : Detection des doublons ---
    dup_mask = df_clean.duplicated(keep="first")
    dup_count = int(dup_mask.sum())
    if dup_count > 0:
        penalty = min(25, dup_count * 5)
        score -= penalty
        error_counts["Doublons"] += dup_count
        for idx in df_clean[dup_mask].index:
            row_errors[idx].append("Ligne en doublon exact")
        decision_trace.append(
            {
                "rule": "Unicite des enregistrements",
                "status": "FAILED",
                "penalty": -penalty,
                "details": f"{dup_count} ligne(s) en double detectee(s). Risque de double comptage.",
            }
        )
    else:
        decision_trace.append(
            {
                "rule": "Unicite des enregistrements",
                "status": "PASSED",
                "penalty": 0,
                "details": "Aucun doublon detecte dans le jeu de donnees.",
            }
        )

    # --- REGLE 2 : Detection des valeurs manquantes (Null / Vide) ---
    null_rows_mask = df_clean.isnull().any(axis=1)
    null_rows_count = int(null_rows_mask.sum())
    if null_rows_count > 0:
        penalty = min(25, int((null_rows_count / total_rows) * 50) + 5)
        score -= penalty
        error_counts["Valeurs vides"] += null_rows_count
        for idx in df_clean[null_rows_mask].index:
            missing_cols = df_clean.columns[df_clean.iloc[idx].isnull()].tolist()
            row_errors[idx].append(f"Champ(s) vide(s) : {', '.join(missing_cols)}")
        decision_trace.append(
            {
                "rule": "Completude des donnees",
                "status": "FAILED",
                "penalty": -penalty,
                "details": f"{null_rows_count} ligne(s) contiennent des valeurs manquantes.",
            }
        )
    else:
        decision_trace.append(
            {
                "rule": "Completude des donnees",
                "status": "PASSED",
                "penalty": 0,
                "details": "Toutes les cellules requises sont renseignees.",
            }
        )

    # --- REGLE 3 : Coherence numerique (valeurs negatives & ages impossibles & outliers) ---
    neg_count = 0
    outlier_count = 0
    numeric_cols = []

    for col in df_clean.columns:
        numeric_series = pd.to_numeric(df_clean[col], errors="coerce")
        if numeric_series.notnull().sum() >= max(1, int(total_rows * 0.5)):
            numeric_cols.append((col, numeric_series))
            col_lower = col.lower()
            # Verifier valeurs negatives sur colonnes metier
            if any(
                k in col_lower
                for k in ["prix", "montant", "quantite", "qte", "salaire", "age", "total", "cout", "price", "amount"]
            ):
                neg_idx = numeric_series[numeric_series < 0].index
                for idx in neg_idx:
                    neg_count += 1
                    row_errors[idx].append(f"Valeur negative interdite sur '{col}' ({numeric_series.iloc[idx]})")

            # Verifier age aberrant
            if "age" in col_lower:
                bad_age_idx = numeric_series[(numeric_series < 0) | (numeric_series > 120)].index
                for idx in bad_age_idx:
                    outlier_count += 1
                    row_errors[idx].append(f"Age incoherent sur '{col}' ({numeric_series.iloc[idx]})")

            # Detection d'outliers statistiques (IQR) si assez de lignes
            valid_nums = numeric_series.dropna()
            if len(valid_nums) >= 5 and "id" not in col_lower:
                q1 = valid_nums.quantile(0.25)
                q3 = valid_nums.quantile(0.75)
                iqr = q3 - q1
                if iqr > 0:
                    upper_bound = q3 + 3.0 * iqr
                    extreme_idx = numeric_series[numeric_series > upper_bound].index
                    for idx in extreme_idx:
                        outlier_count += 1
                        row_errors[idx].append(
                            f"Valeur aberrante (extreme) sur '{col}' ({numeric_series.iloc[idx]})"
                        )

    if neg_count > 0:
        penalty = min(25, neg_count * 7)
        score -= penalty
        error_counts["Valeurs negatives"] += neg_count
        decision_trace.append(
            {
                "rule": "Coherence des grandeurs positives",
                "status": "FAILED",
                "penalty": -penalty,
                "details": f"{neg_count} valeur(s) negative(s) detectee(s) sur des colonnes strictement positives.",
            }
        )
    else:
        decision_trace.append(
            {
                "rule": "Coherence des grandeurs positives",
                "status": "PASSED",
                "penalty": 0,
                "details": "Aucune valeur negative aberrante detectee.",
            }
        )

    if outlier_count > 0:
        penalty = min(15, outlier_count * 5)
        score -= penalty
        error_counts["Valeurs aberrantes"] += outlier_count
        decision_trace.append(
            {
                "rule": "Detection d'anomalies statistiques (Outliers)",
                "status": "FAILED",
                "penalty": -penalty,
                "details": f"{outlier_count} valeur(s) statistiquement extreme(s) fausse(nt) la moyenne.",
            }
        )

    # --- REGLE 4 : Coherence chronologique des dates ---
    date_cols = [c for c in df_clean.columns if "date" in c.lower()]
    parsed_dates = {}
    date_errors = 0

    for col in date_cols:
        parsed = pd.to_datetime(df_clean[col], errors="coerce")
        parsed_dates[col] = parsed
        invalid_d = df_clean[col].notnull() & parsed.isnull()
        for idx in df_clean[invalid_d].index:
            date_errors += 1
            row_errors[idx].append(f"Format de date invalide sur '{col}'")

    # Si on trouve commande et livraison, verifier livraison >= commande
    cmd_cols = [c for c in date_cols if "commande" in c.lower() or "debut" in c.lower() or "start" in c.lower()]
    liv_cols = [c for c in date_cols if "livraison" in c.lower() or "fin" in c.lower() or "end" in c.lower()]
    if cmd_cols and liv_cols:
        c_start = parsed_dates[cmd_cols[0]]
        c_end = parsed_dates[liv_cols[0]]
        bad_chrono = (c_start.notnull()) & (c_end.notnull()) & (c_end < c_start)
        for idx in df_clean[bad_chrono].index:
            date_errors += 1
            row_errors[idx].append(f"Chronologie impossible : {liv_cols[0]} anterieure a {cmd_cols[0]}")

    if date_errors > 0:
        penalty = min(20, date_errors * 6)
        score -= penalty
        error_counts["Incoherences dates"] += date_errors
        decision_trace.append(
            {
                "rule": "Coherence temporelle",
                "status": "FAILED",
                "penalty": -penalty,
                "details": f"{date_errors} anomalie(s) de date ou d'ordre chronologique detectee(s).",
            }
        )

    # --- REGLE 5 : Validation format Email ---
    email_cols = [c for c in df_clean.columns if "email" in c.lower() or "mail" in c.lower()]
    email_errors = 0
    email_regex = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    for col in email_cols:
        for idx, val in df_clean[col].dropna().items():
            if not email_regex.match(str(val).strip()):
                email_errors += 1
                row_errors[idx].append(f"Format email invalide ({val})")

    if email_errors > 0:
        penalty = min(15, email_errors * 5)
        score -= penalty
        error_counts["Formats invalides"] += email_errors
        decision_trace.append(
            {
                "rule": "Validite syntaxique (Emails)",
                "status": "FAILED",
                "penalty": -penalty,
                "details": f"{email_errors} adresse(s) email mal formatee(s).",
            }
        )

    # --- CALCUL FINAL DU SCORE & VERDICT ---
    trust_score = max(0, min(100, int(score)))
    if trust_score >= 85:
        verdict = "CONFIANCE ELEVEE"
    elif trust_score >= 50:
        verdict = "CONFIANCE MOYENNE"
    else:
        verdict = "NON FIABLE"

    # Construction du tableau des lignes auditees
    rows_output = []
    valid_indices = []
    for idx in range(total_rows):
        errs = row_errors[idx]
        is_valid = len(errs) == 0
        if is_valid:
            valid_indices.append(idx)
        raw_row = df.iloc[idx].fillna("").to_dict()
        clean_row = {str(k): ("" if pd.isna(v) else str(v)) for k, v in raw_row.items()}
        rows_output.append(
            {
                "row_number": idx + 1,
                "is_valid": is_valid,
                "errors": errs,
                "data": clean_row,
            }
        )

    valid_rows_count = len(valid_indices)
    error_rows_count = total_rows - valid_rows_count

    # --- ANALYSE D'IMPACT (AVANT vs APRES NETTOYAGE) ---
    impact_analysis = None
    target_metric = None
    for col, series in numeric_cols:
        if "id" not in col.lower():
            target_metric = (col, series)
            break

    if target_metric is not None:
        col_name, series = target_metric
        raw_mean = float(series.dropna().mean()) if len(series.dropna()) > 0 else 0.0
        clean_series = series.iloc[valid_indices].dropna()
        clean_mean = float(clean_series.mean()) if len(clean_series) > 0 else 0.0

        if clean_mean != 0:
            bias = ((raw_mean - clean_mean) / abs(clean_mean)) * 100
            bias_str = f"{bias:+.1f}%"
        else:
            bias_str = "0.0%"

        impact_analysis = {
            "metric_name": f"Moyenne ({col_name})",
            "raw_value": round(raw_mean, 2),
            "clean_value": round(clean_mean, 2),
            "bias_percentage": bias_str,
        }

    # --- GENERATION DU CSV NETTOYE ---
    cleaned_df = df.iloc[valid_indices]
    cleaned_csv_str = cleaned_df.to_csv(index=False)

    # Breakdown pour les graphiques (garder uniquement ceux > 0 ou afficher le top)
    breakdown_list = [{"type": k, "count": v} for k, v in error_counts.items() if v > 0]
    if not breakdown_list:
        breakdown_list = [{"type": "Aucune anomalie", "count": 0}]

    return {
        "filename": filename,
        "trust_score": trust_score,
        "verdict": verdict,
        "summary": {
            "total_rows": total_rows,
            "valid_rows": valid_rows_count,
            "error_rows": error_rows_count,
        },
        "impact_analysis": impact_analysis,
        "decision_trace": decision_trace,
        "error_breakdown": breakdown_list,
        "rows": rows_output,
        "cleaned_csv": cleaned_csv_str,
    }


def parse_uploaded_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    lower_name = filename.lower()
    if lower_name.endswith(".csv"):
        # Essayer virgule puis point-virgule (frequent en Europe/Tunisie)
        text = file_bytes.decode("utf-8-sig", errors="replace")
        sep = ";" if text.splitlines()[0].count(";") > text.splitlines()[0].count(",") else ","
        return pd.read_csv(io.StringIO(text), sep=sep)
    elif lower_name.endswith(".json"):
        text = file_bytes.decode("utf-8-sig", errors="replace")
        return pd.read_json(io.StringIO(text))
    else:
        raise ValueError("Format non supporte. Utilisez un fichier .csv ou .json")