# orchestrator.py
from typing import Dict, Any, List
import time

from core_cyber.pii_sanitizer import HIPAASanitizer
from core_cyber.audit_ledger import MerkleAuditLedger
from core_cyber.guardrails import SecurityGuardrails
from core_eee.transit_engine import TransitAccessibilityEngine
from core_eee.resource_optimizer import NGOQueueOptimizer
from core_eee.telecom_queue import TelecomMessageQueue
from core_aiml.sdoh_detective import SDoHDetectiveAgent
from core_aiml.community_broker import CommunityBrokerAgent
from core_aiml.patient_liaison import PatientLiaisonAgent
from data.community_db import COMMUNITY_SERVICES_DB

class SDoHBrokerOrchestrator:
    """
    Master Multi-Agent Orchestrator for the SDoH Last-Mile Broker.
    Executes the 6-stage pipeline across Cybersecurity, AIML, and EEE subsystems.
    """

    def __init__(self):
        self.sanitizer = HIPAASanitizer()
        self.ledger = MerkleAuditLedger()
        self.guardrails = SecurityGuardrails()
        self.transit_engine = TransitAccessibilityEngine()
        self.optimizer = NGOQueueOptimizer(daily_budget_usd=1000.0)
        self.telecom = TelecomMessageQueue()
        self.detective = SDoHDetectiveAgent()
        self.broker = CommunityBrokerAgent()
        self.liaison = PatientLiaisonAgent()

    def process_case(self, case: Dict[str, Any]) -> Dict[str, Any]:
        execution_start = time.time()
        results = {}

        raw_note = case["unstructured_note"]

        # Dynamically detect if a custom name is written in the note
        detected_name = self.detective.extract_patient_name(raw_note)
        patient_name = detected_name if detected_name else case.get("patient_name", "Valued Patient")
        case["patient_name"] = patient_name

        patient_meta = {
            "patient_name": patient_name,
            "phone": case.get("phone", "+1-214-555-0100"),
            "mrn": case.get("mrn", "MRN-ACTIVE"),
            "zip_code": case.get("zip_code", "75216")
        }

        # -------------------------------------------------------------
        # STAGE 1: CYBERSECURITY - PII DE-IDENTIFICATION & FIREWALL
        # -------------------------------------------------------------
        is_safe, firewall_msg = self.guardrails.inspect_input(raw_note)
        deidentified_note, pii_report = self.sanitizer.deidentify(raw_note, patient_meta)
        patient_pseudo_id = list(self.sanitizer.vault.keys())[-1] if self.sanitizer.vault else "PATIENT_SURROGATE_ANON"

        block_1 = self.ledger.log_event(
            stage="STAGE_1_HIPAA_DEIDENTIFICATION",
            actor="CYBER_SANITIZER_AGENT",
            payload={
                "patient_pseudo_id": patient_pseudo_id,
                "redactions_count": pii_report["redactions_count"],
                "firewall_status": firewall_msg,
                "is_hipaa_clean": pii_report["is_hipaa_clean"]
            }
        )
        results["stage_1_cyber"] = {
            "patient_pseudo_id": patient_pseudo_id,
            "deidentified_note": deidentified_note,
            "pii_report": pii_report,
            "firewall_status": firewall_msg,
            "audit_block": block_1.to_dict()
        }

        # -------------------------------------------------------------
        # STAGE 2: AIML - SDoH DETECTIVE & Z-CODE EXTRACTION
        # -------------------------------------------------------------
        sdoh_analysis = self.detective.extract_sdoh(deidentified_note)
        block_2 = self.ledger.log_event(
            stage="STAGE_2_SDOH_EXTRACTION",
            actor="AIML_DETECTIVE_AGENT",
            payload={
                "icd10_z_code": sdoh_analysis["icd10_z_code"],
                "category": sdoh_analysis["category"],
                "confidence": sdoh_analysis["confidence_score"]
            }
        )
        results["stage_2_aiml"] = {
            "sdoh_analysis": sdoh_analysis,
            "audit_block": block_2.to_dict()
        }

        # -------------------------------------------------------------
        # STAGE 3: EEE - TRANSIT DESERT & ACCESSIBILITY MODELING
        # -------------------------------------------------------------
        transit_report = self.transit_engine.analyze_accessibility(
            patient_zip=case.get("zip_code", "75216"),
            note_text=raw_note,
            has_mobility_impairment=True
        )
        block_3 = self.ledger.log_event(
            stage="STAGE_3_TRANSIT_OPTIMIZATION",
            actor="EEE_TRANSIT_ENGINE",
            payload={
                "origin_zip": case.get("zip_code", "75216"),
                "transit_desert_score": transit_report["transit_desert_index_score"],
                "time_saved_mins": transit_report["time_saved_mins_via_rideshare"],
                "recommended_service_id": transit_report["recommended_service_id"]
            }
        )
        results["stage_3_eee_transit"] = {
            "transit_report": transit_report,
            "audit_block": block_3.to_dict()
        }

        # -------------------------------------------------------------
        # STAGE 4: AIML - COMMUNITY BROKER & FORM SYNTHESIS
        # -------------------------------------------------------------
        preferred_svc_id = transit_report["recommended_service_id"] if sdoh_analysis["icd10_z_code"] == "Z59.82" else None
        broker_match = self.broker.match_service(
            sdoh_result=sdoh_analysis,
            patient_profile=case,
            services_db=COMMUNITY_SERVICES_DB,
            preferred_service_id=preferred_svc_id
        )
        selected_program = broker_match["selected_program"]

        form_payload = self.broker.generate_intake_form_payload(
            patient_pseudo_id=patient_pseudo_id,
            program=selected_program,
            sdoh_data=sdoh_analysis,
            patient_data=case
        )
        block_4 = self.ledger.log_event(
            stage="STAGE_4_INTAKE_FORM_GENERATION",
            actor="AIML_BROKER_AGENT",
            payload={
                "application_id": form_payload["application_id"],
                "ngo_destination": selected_program["name"],
                "benefit": selected_program["description"]
            }
        )
        results["stage_4_aiml_broker"] = {
            "broker_match": broker_match,
            "form_payload": form_payload,
            "audit_block": block_4.to_dict()
        }

        # -------------------------------------------------------------
        # STAGE 5: EEE - RESOURCE ALLOCATION & OPTIMIZATION QUEUE
        # -------------------------------------------------------------
        mock_candidates = [
            {
                "patient_pseudo_id": patient_pseudo_id,
                "preferred_service_id": selected_program["id"],
                "clinical_urgency": sdoh_analysis["urgency"],
                "sdoh_severity": sdoh_analysis["severity_score"],
                "transit_friction": transit_report["transit_desert_index_score"]
            }
        ]
        alloc_result = self.optimizer.optimize_allocation(mock_candidates, COMMUNITY_SERVICES_DB)
        block_5 = self.ledger.log_event(
            stage="STAGE_5_RESOURCE_ALLOCATION",
            actor="EEE_OPTIMIZER_ENGINE",
            payload={
                "allocated_count": alloc_result["allocated_count"],
                "remaining_budget_usd": alloc_result["remaining_budget_usd"]
            }
        )
        results["stage_5_eee_optimizer"] = {
            "allocation_result": alloc_result,
            "audit_block": block_5.to_dict()
        }

        # -------------------------------------------------------------
        # STAGE 6: EEE TELECOM & AIML PATIENT LIAISON (SMS CLOSED-LOOP)
        # -------------------------------------------------------------
        sms_package = self.liaison.generate_sms(
            patient_name=patient_name,
            language=case.get("preferred_language", "English"),
            program=selected_program,
            sdoh_data=sdoh_analysis
        )
        telecom_dispatch = self.telecom.dispatch_sms(
            recipient_phone_masked=case.get("phone", "+1-214-555-0100")[:6] + "XXXX",
            message_body=sms_package["sms_body"]
        )
        block_6 = self.ledger.log_event(
            stage="STAGE_6_PATIENT_SMS_DISPATCH",
            actor="AIML_LIAISON_AND_EEE_GATEWAY",
            payload={
                "msg_id": telecom_dispatch["msg_id"],
                "language": sms_package["language"],
                "carrier_latency_ms": telecom_dispatch["carrier_latency_ms"],
                "status": telecom_dispatch["status"]
            }
        )
        results["stage_6_sms_liaison"] = {
            "sms_package": sms_package,
            "telecom_dispatch": telecom_dispatch,
            "audit_block": block_6.to_dict()
        }

        results["integrity_report"] = self.ledger.verify_integrity()
        results["execution_time_sec"] = round(time.time() - execution_start, 3)

        return results
