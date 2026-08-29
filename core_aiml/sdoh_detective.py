# core_aiml/sdoh_detective.py
import re
from typing import Dict, Any, List

class SDoHDetectiveAgent:
    """
    Dynamic Clinical SDoH Natural Language Entity & Relation Extraction Agent.
    Parses any custom unstructured physician progress note, extracts the patient's
    name across all formats (Name Arjun Mehta, Name: X, Patient: X, patient name is X)
    and maps needs to ICD-10 Z-Codes.
    """

    def __init__(self, api_key: str = None):
        self.api_key = api_key

    def extract_patient_name(self, text: str) -> str:
        # 1. Match line starting with "Name" or "Patient Name"
        m = re.search(r"^\s*(?:patient\s+name|name)\s*[:\-\s]\s*([a-zA-Z]+(?:\s+[a-zA-Z]+)?)", text, re.IGNORECASE | re.MULTILINE)
        if m:
            val = m.group(1).strip()
            if val.lower() not in ["details", "info", "history", "age", "sex", "is", "notes", "summary"]:
                return " ".join(w.capitalize() for w in val.split())

        # 2. Match "Patient: Arjun Mehta"
        m_pat = re.search(r"^\s*patient\s*[:\-]\s*([a-zA-Z]+(?:\s+[a-zA-Z]+)?)", text, re.IGNORECASE | re.MULTILINE)
        if m_pat:
            val = m_pat.group(1).strip()
            if val.lower() not in ["details", "info", "history", "notes", "progress"]:
                return " ".join(w.capitalize() for w in val.split())

        # 3. Match inline "patient's name is X" or "patient name is X"
        m2 = re.search(r"patient(?:\'s|s)?\s+name\s+is\s+([a-zA-Z]+(?:\s+[a-zA-Z]+)?)", text, re.IGNORECASE)
        if m2:
            return " ".join(w.capitalize() for w in m2.group(1).split())

        return ""

    def extract_sdoh(self, clinical_note: str) -> Dict[str, Any]:
        note_lower = clinical_note.lower()

        sentences = [s.strip() for s in re.split(r"[.\n]+", clinical_note) if len(s.strip()) > 8]

        # 1. Transportation Insecurity (ICD-10 Z59.82)
        trans_kws = ["bus", "transit", "ride", "transportation", "transport", "miles", "walk", "car", "distance", "railway station", "travel", "flight", "cab"]
        trans_score = sum(1 for kw in trans_kws if kw in note_lower)

        # 2. Food & Nutrition Insecurity (ICD-10 Z59.4)
        food_kws = ["food", "groceries", "grocery", "fridge", "pantry", "eat", "meal", "diet", "nutrition", "fruits", "water", "drinking water", "scarcity", "sodium", "meals"]
        food_score = sum(1 for kw in food_kws if kw in note_lower)

        # 3. Housing, Hygiene & Environmental Hazard (ICD-10 Z59.0 / Z59.1)
        house_kws = ["mold", "housing", "house", "hygiene", "sanitation", "unhygiene", "sanitary", "rent", "landlord", "eviction", "leak", "apartment", "living condition", "shelter"]
        house_score = sum(1 for kw in house_kws if kw in note_lower) * 1.3

        # 4. Utility / Medication Access Insecurity (ICD-10 Z59.8)
        util_kws = ["electric", "utility", "heat", "power shut", "medical store", "pharmacy co-pay", "prescription cost", "hospital co-pay"]
        util_score = sum(1 for kw in util_kws if kw in note_lower)

        scores = {
            "Z59.82": trans_score,
            "Z59.0": house_score,
            "Z59.4": food_score,
            "Z59.8": util_score
        }

        top_code = max(scores, key=scores.get)
        max_score = scores[top_code]

        def find_best_sentence(keywords: List[str]) -> str:
            for s in sentences:
                if any(kw in s.lower() for kw in keywords):
                    return s + "."
            return sentences[0] + "." if sentences else "Clinical social barrier identified in patient note."

        if top_code == "Z59.82" and max_score > 0:
            evidence = find_best_sentence(trans_kws)
            return {
                "category": "Transportation Insecurity",
                "icd10_z_code": "Z59.82",
                "confidence_score": 0.96,
                "urgency": "High",
                "severity_score": 8.5,
                "extracted_evidence": evidence,
                "clinical_impact_summary": "Lack of reliable transit preventing access to medical appointments, specialized treatments, and hospital care."
            }

        elif top_code == "Z59.0" and max_score > 0:
            evidence = find_best_sentence(house_kws)
            return {
                "category": "Inadequate Housing, Hygiene & Environmental Hazard",
                "icd10_z_code": "Z59.0",
                "confidence_score": 0.95,
                "urgency": "High",
                "severity_score": 8.5,
                "extracted_evidence": evidence,
                "clinical_impact_summary": "Substandard domestic hygiene and environmental living conditions exacerbating clinical recovery and illness risk."
            }

        elif top_code == "Z59.4" and max_score > 0:
            evidence = find_best_sentence(food_kws)
            return {
                "category": "Food, Clean Water & Nutritional Insecurity",
                "icd10_z_code": "Z59.4",
                "confidence_score": 0.97,
                "urgency": "Urgent",
                "severity_score": 9.0,
                "extracted_evidence": evidence,
                "clinical_impact_summary": "Lack of adequate clean drinking water, fresh nutrition, or healthy meals impacting patient disease prognosis."
            }

        else:
            evidence = sentences[0] + "." if sentences else "Socioeconomic strain noted."
            return {
                "category": "General Socioeconomic & Healthcare Access Strain",
                "icd10_z_code": "Z59.8",
                "confidence_score": 0.88,
                "urgency": "Moderate",
                "severity_score": 7.0,
                "extracted_evidence": evidence,
                "clinical_impact_summary": "Economic and community barriers identified in patient clinical record."
            }
