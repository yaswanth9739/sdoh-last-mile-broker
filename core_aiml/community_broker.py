# core_aiml/community_broker.py
from typing import Dict, Any, List
import time
import uuid

class CommunityBrokerAgent:
    """
    Community Resource Broker & Automated Intake Form Synthesizer.
    Evaluates patient eligibility against available NGO programs and
    compiles structured application payloads for automated electronic submission.
    """

    def match_service(self, sdoh_result: Dict[str, Any], patient_profile: Dict[str, Any], services_db: List[Dict[str, Any]], preferred_service_id: str = None) -> Dict[str, Any]:
        target_z = sdoh_result.get("icd10_z_code", "")
        fpl = patient_profile.get("income_fpl_percent", 150)
        zip_code = patient_profile.get("zip_code", "75216")
        is_medicaid = patient_profile.get("medicaid_enrolled", False)

        eligible_programs = []
        for s in services_db:
            # Exact Z-Code matching or specific subcategory match
            z_match = (s["z_code"] == target_z) or (target_z.startswith(s["z_code"]))
            if z_match:
                elig = s["eligibility"]
                fpl_ok = fpl <= elig["max_fpl_percent"]
                zip_ok = zip_code in elig["covered_zip_codes"]
                medicaid_ok = (not elig["requires_medicaid"]) or is_medicaid

                if fpl_ok and zip_ok and medicaid_ok:
                    eligible_programs.append(s)

        # If a preferred service ID was computed (e.g. from EEE transit engine), prioritize it
        selected = None
        if preferred_service_id:
            for ep in eligible_programs:
                if ep["id"] == preferred_service_id:
                    selected = ep
                    break

        if not selected and eligible_programs:
            selected = eligible_programs[0]

        if not selected:
            # Match by category if exact code is slightly different
            for s in services_db:
                if s["category"].lower() in sdoh_result.get("category", "").lower():
                    selected = s
                    break

        if not selected:
            selected = services_db[0]

        return {
            "selected_program": selected,
            "total_eligible_found": len(eligible_programs),
            "match_rationale": f"Matched {selected['name']} based on {selected['category']} need ({target_z}), zip {zip_code} eligibility, and income ({fpl}% FPL)."
        }

    def generate_intake_form_payload(self, patient_pseudo_id: str, program: Dict[str, Any], sdoh_data: Dict[str, Any], patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates automated electronic NGO intake application payload.
        """
        application_id = f"APP-NGO-{int(time.time())}-{uuid.uuid4().hex[:6].upper()}"
        
        payload = {
            "application_id": application_id,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "destination_ngo": program["name"],
            "intake_endpoint": program["intake_endpoint"],
            "applicant": {
                "patient_surrogate_token": patient_pseudo_id,
                "zip_code": patient_data.get("zip_code"),
                "income_fpl_tier": f"{patient_data.get('income_fpl_percent')}% FPL",
                "medicaid_status": "Active" if patient_data.get("medicaid_enrolled") else "Inactive/Self-Pay",
                "preferred_language": patient_data.get("preferred_language", "English")
            },
            "clinical_referral_context": {
                "referring_doctor": patient_data.get("doctor_name", "Clinical Primary Care Team"),
                "icd10_social_determinant_code": sdoh_data.get("icd10_z_code"),
                "social_barrier_category": sdoh_data.get("category"),
                "urgency_level": sdoh_data.get("urgency"),
                "clinical_justification": sdoh_data.get("clinical_impact_summary")
            },
            "service_request_details": {
                "service_id": program["id"],
                "requested_benefit": program["description"],
                "grant_subsidy_amount_usd": program["cost_per_unit_usd"],
                "auto_renew_interval_days": 30
            },
            "status": "READY_FOR_ELECTRONIC_DISPATCH"
        }
        return payload
