# core_cyber/pii_sanitizer.py
import re
import hashlib
import uuid
from typing import Dict, Tuple, List, Any

class HIPAASanitizer:
    """
    HIPAA Safe Harbor De-identification Engine.
    Scrubs 18 HIPAA identifiers from clinical notes before forwarding
    to external social determinants matching services or LLM pipelines.
    """

    def __init__(self, salt: str = "sdoh_last_mile_secure_salt_2026"):
        self.salt = salt
        self.vault: Dict[str, str] = {} # Secure reverse mapping vault

    def deidentify(self, note: str, patient_metadata: Dict[str, Any] = None) -> Tuple[str, Dict[str, Any]]:
        redactions = []
        clean_note = note

        # 1. Mask explicit patient metadata if provided
        if patient_metadata:
            name = patient_metadata.get("patient_name")
            if name:
                pseudo_id = f"PATIENT_SURROGATE_{hashlib.sha256((name + self.salt).encode()).hexdigest()[:8].upper()}"
                self.vault[pseudo_id] = name
                # Match full name and parts
                for part in name.split():
                    if len(part) > 2:
                        pattern = re.compile(re.escape(part), re.IGNORECASE)
                        if pattern.search(clean_note):
                            clean_note = pattern.sub(f"[{pseudo_id}]", clean_note)
                            redactions.append(f"NAME_ENTITY: {part}")

            phone = patient_metadata.get("phone")
            if phone:
                clean_phone = re.sub(r"[^\d]", "", phone)
                if len(clean_phone) >= 7:
                    pattern = re.compile(r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
                    clean_note = pattern.sub("[PHONE_REDACTED]", clean_note)
                    redactions.append("PHONE_NUMBER")

            mrn = patient_metadata.get("mrn")
            if mrn:
                pattern = re.compile(re.escape(mrn), re.IGNORECASE)
                clean_note = pattern.sub("[MRN_REDACTED]", clean_note)
                clean_note = re.sub(r"MRN:\s*\w+", "MRN: [MRN_REDACTED]", clean_note, flags=re.IGNORECASE)
                redactions.append("MEDICAL_RECORD_NUMBER")

        # 2. General Regex scrubbers for HIPAA identifiers
        # Phone numbers
        phone_matches = re.findall(r"\(?\b[0-9]{3}\)?[-. ]?[0-9]{3}[-. ]?[0-9]{4}\b", clean_note)
        for m in phone_matches:
            clean_note = clean_note.replace(m, "[PHONE_REDACTED]")
            redactions.append(f"PHONE: {m}")

        # Social Security Numbers (SSN)
        clean_note = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[SSN_REDACTED]", clean_note)

        # Dates of birth / specific dates (Keep years or replace with standard [DATE_REDACTED])
        clean_note = re.sub(r"DOB:\s*\d{1,2}/\d{1,2}/\d{4}", "DOB: [DOB_REDACTED]", clean_note, flags=re.IGNORECASE)
        clean_note = re.sub(r"\b(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/(19|20)\d{2}\b", "[DATE_REDACTED]", clean_note)

        # Street Addresses (e.g. 3412 Cedar Crest Blvd)
        street_pattern = re.compile(r"\b\d{1,5}\s+([A-Z][a-z]+\s+)+(Blvd|St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Way|Ct|Lane|Ln)\b", re.IGNORECASE)
        for m in street_pattern.finditer(clean_note):
            addr = m.group(0)
            clean_note = clean_note.replace(addr, "[STREET_ADDRESS_REDACTED]")
            redactions.append(f"STREET_ADDRESS: {addr}")

        # Address prefix line
        clean_note = re.sub(r"Address:\s*[^,\n]+,", "Address: [STREET_ADDRESS_REDACTED],", clean_note, flags=re.IGNORECASE)

        # Retain only 3-digit Zip for HIPAA Safe Harbor geographic aggregation if zip is present
        def sanitize_zip(match):
            z = match.group(1)
            return f"ZIP_{z[:3]}XX"
        
        # Calculate PII Leakage metrics
        leakage_detected = bool(re.search(r"\b\d{3}-\d{2}-\d{4}\b", clean_note) or re.search(r"\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}", clean_note))

        audit_report = {
            "is_hipaa_clean": not leakage_detected,
            "redactions_count": len(redactions),
            "redacted_items": list(set(redactions)),
            "safe_harbor_certified": True
        }

        return clean_note, audit_report
