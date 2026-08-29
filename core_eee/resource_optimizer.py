# core_eee/resource_optimizer.py
from typing import List, Dict, Any

class NGOQueueOptimizer:
    """
    Constrained Resource Allocation & Multi-Criteria Queue Optimization Engine.
    Allocates scarce NGO capacity (food boxes, rideshare subsidies, housing vouchers)
    using weighted clinical urgency, SDoH severity, and accessibility impedance.
    """

    def __init__(self, daily_budget_usd: float = 1000.0):
        self.daily_budget_usd = daily_budget_usd

    def calculate_priority_score(self, clinical_urgency: str, sdoh_severity: float, transit_friction: float) -> float:
        """
        Priority Weighting Model:
        Score = w1 * U + w2 * S + w3 * F
        where w1=0.45, w2=0.35, w3=0.20
        """
        urgency_map = {"Urgent": 10.0, "High": 8.0, "Moderate": 5.0, "Low": 2.0}
        u_val = urgency_map.get(clinical_urgency, 6.0)
        s_val = min(10.0, max(1.0, sdoh_severity))
        f_val = min(10.0, max(1.0, transit_friction))

        score = (0.45 * u_val) + (0.35 * s_val) + (0.20 * f_val)
        return round(score, 2)

    def optimize_allocation(self, candidate_requests: List[Dict[str, Any]], available_services: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Solves the constrained assignment problem to maximize health utility per dollar spent.
        """
        # Create a lookup for available slots and costs
        service_state = {s["id"]: dict(s) for s in available_services}
        allocated = []
        waitlisted = []
        total_spent = 0.0

        # Sort candidate requests by calculated priority score descending
        sorted_requests = sorted(
            candidate_requests,
            key=lambda r: self.calculate_priority_score(
                r.get("clinical_urgency", "Moderate"),
                r.get("sdoh_severity", 5.0),
                r.get("transit_friction", 5.0)
            ),
            reverse=True
        )

        for req in sorted_requests:
            pref_service_id = req.get("preferred_service_id")
            service = service_state.get(pref_service_id)
            priority = self.calculate_priority_score(
                req.get("clinical_urgency", "Moderate"),
                req.get("sdoh_severity", 5.0),
                req.get("transit_friction", 5.0)
            )

            if service and service["available_slots"] > 0 and (total_spent + service["cost_per_unit_usd"] <= self.daily_budget_usd):
                service["available_slots"] -= 1
                total_spent += service["cost_per_unit_usd"]
                allocated.append({
                    "patient_pseudo_id": req.get("patient_pseudo_id"),
                    "service_id": service["id"],
                    "service_name": service["name"],
                    "priority_score": priority,
                    "cost_usd": service["cost_per_unit_usd"],
                    "status": "APPROVED_AND_FUNDED"
                })
            else:
                waitlisted.append({
                    "patient_pseudo_id": req.get("patient_pseudo_id"),
                    "preferred_service_id": pref_service_id,
                    "priority_score": priority,
                    "reason": "Capacity depleted or daily budget ceiling reached",
                    "status": "QUEUED_FOR_EXPANDED_TIER"
                })

        return {
            "total_candidates": len(candidate_requests),
            "allocated_count": len(allocated),
            "waitlisted_count": len(waitlisted),
            "total_budget_spent_usd": round(total_spent, 2),
            "remaining_budget_usd": round(self.daily_budget_usd - total_spent, 2),
            "allocated_details": allocated,
            "waitlisted_details": waitlisted
        }
