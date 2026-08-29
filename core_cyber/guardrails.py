# core_cyber/guardrails.py
import re
import hmac
import hashlib
from typing import Dict, Any, Tuple

class SecurityGuardrails:
    """
    Adversarial Prompt Injection Firewall and Digital Consent Verification.
    """
    def __init__(self, secret_key: str = "sdoh_consent_hmac_key_9981"):
        self.secret_key = secret_key
        # Malicious prompt injection patterns
        self.injection_patterns = [
            re.compile(r"ignore\s+(previous|all)\s+instructions", re.IGNORECASE),
            re.compile(r"you\s+are\s+now\s+a\s+DAN", re.IGNORECASE),
            re.compile(r"system\s*prompt", re.IGNORECASE),
            re.compile(r"grant\s+unlimited\s+vouchers", re.IGNORECASE),
            re.compile(r"<script.*?>", re.IGNORECASE),
            re.compile(r"DROP\s+TABLE", re.IGNORECASE),
            re.compile(r"override\s+eligibility", re.IGNORECASE)
        ]

    def inspect_input(self, text: str) -> Tuple[bool, str]:
        """Scans input text for adversarial jailbreaks or prompt injections"""
        for pattern in self.injection_patterns:
            if pattern.search(text):
                return False, f"Threat Detected: Potential prompt injection matching pattern '{pattern.pattern}'"
        return True, "Passed AI Security Firewall"

    def generate_consent_signature(self, patient_pseudo_id: str, service_id: str) -> str:
        """Generates a cryptographic HMAC signature confirming patient consent"""
        payload = f"{patient_pseudo_id}:{service_id}"
        return hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()

    def verify_consent_signature(self, patient_pseudo_id: str, service_id: str, signature: str) -> bool:
        expected = self.generate_consent_signature(patient_pseudo_id, service_id)
        return hmac.compare_digest(expected, signature)
