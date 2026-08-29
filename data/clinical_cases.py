# data/clinical_cases.py

CLINICAL_CASES = [
    {
        "case_id": "CASE_TX_901",
        "patient_name": "Maria Elena Rodriguez",
        "mrn": "MRN-884920",
        "dob": "1968-04-12",
        "preferred_language": "Spanish",
        "phone": "+1-214-555-0193",
        "zip_code": "75216",
        "income_fpl_percent": 140,
        "medicaid_enrolled": True,
        "clinical_diagnosis": "Type 2 Diabetes Mellitus with uncontrolled hyperglycemia (HbA1c 10.4%)",
        "doctor_name": "Dr. Sarah Jenkins, MD (Internal Medicine)",
        "visit_date": "2026-08-28",
        "unstructured_note": """
PATIENT PROGRESS NOTE:
Patient: Maria Elena Rodriguez | MRN: 884920 | DOB: 04/12/1968 | Phone: (214) 555-0193
Address: 3412 Cedar Crest Blvd, Dallas, TX 75216

SUBJECTIVE:
Maria is a 58-year-old female presenting for 6-month diabetic follow-up. She missed her previous two scheduled appointments in June and July. Today she reports recurrent fatigue, blurred vision, and persistent polyuria. When questioned regarding missed follow-ups and diabetic education classes, patient tearfully explained that the local municipal bus route (#14) connecting her neighborhood to the hospital clinic was canceled last spring. She does not own an automobile and walking the 3.8 miles in summer heat with diabetic neuropathy is physically impossible. She relies on occasional neighbor rides which frequently fall through.

OBJECTIVE:
BP: 142/88 mmHg | HR: 76 bpm | BMI: 31.4 kg/m2
HbA1c today: 10.4% (up from 8.1% 9 months ago). Fingerstick glucose: 248 mg/dL.
Foot exam: Diminished sensation bilaterally in stocking-glove distribution; no active ulcers.

ASSESSMENT & PLAN:
1. Uncontrolled Type 2 Diabetes Mellitus with peripheral neuropathy.
2. Barrier: Severe transportation insecurity directly driving clinic non-attendance and treatment failure. Patient expresses high motivation to attend diabetes management education if transit can be arranged.
3. Will adjust glipizide to 10mg PO daily and reinforce insulin glargine titration. Referral to endocrine education pending transit solution.
        """,
        "ground_truth_sdoh": {
            "category": "Transportation Insecurity",
            "icd10_z_code": "Z59.82",
            "urgency": "High",
            "recommended_action": "Direct door-to-door rideshare voucher for appointment & education classes"
        }
    },
    {
        "case_id": "CASE_TX_902",
        "patient_name": "James Arthur Wilson",
        "mrn": "MRN-331084",
        "dob": "1954-11-03",
        "preferred_language": "English",
        "phone": "+1-214-555-0842",
        "zip_code": "75210",
        "income_fpl_percent": 110,
        "medicaid_enrolled": False,
        "clinical_diagnosis": "Congestive Heart Failure (NYHA Class III), Stage 3 CKD, Essential Hypertension",
        "doctor_name": "Dr. Marcus Vance, MD (Cardiology)",
        "visit_date": "2026-08-27",
        "unstructured_note": """
CARDIOLOGY CLINIC OUTPATIENT NOTE:
Patient: James Arthur Wilson | MRN: 331084 | DOB: 11/03/1954
Address: 1820 Malcolm X Blvd, Dallas, TX 75210 | Phone: (214) 555-0842

CHIEF COMPLAINT & HPI:
Mr. Wilson is a 71-year-old gentleman with ischemic cardiomyopathy (LVEF 35%) presenting with worsening 2+ bilateral lower extremity pitting edema and 6 lb weight gain over 10 days. 
Upon detailed dietary reconciliation, patient admits he has been consuming high-sodium canned soups and processed instant noodles. He explains that his monthly fixed Social Security check was depleted by prescription co-pays on the 18th of the month. His refrigerator is currently bare, and he has been experiencing food scarcity for the past 9 days. The nearest fresh grocery store is over 2 miles away in a known food desert.

PHYSICAL EXAM:
BP: 158/94 mmHg | HR: 82 regular | Weight: 91.2 kg (+2.8 kg from dry baseline)
Cardiovascular: JVP elevated at 8 cm. S1/S2 with trace S3 gallop.
Lungs: Bibasilar crackles on auscultation.
Extremities: 2+ pitting edema to mid-calf bilaterally.

IMPRESSION & PLAN:
1. Acute on chronic decompensated systolic heart failure secondary to dietary indiscretion driven by severe food insecurity and empty pantry.
2. Increased oral Torsemide to 40mg daily for 5 days with potassium repletion.
3. Urgent social need: Patient urgently requires medically tailored, low-sodium grocery delivery to maintain sodium restriction <2000mg/day and prevent impending hospital admission.
        """,
        "ground_truth_sdoh": {
            "category": "Food Insecurity",
            "icd10_z_code": "Z59.4",
            "urgency": "Urgent",
            "recommended_action": "Medically tailored low-sodium fresh grocery delivery"
        }
    },
    {
        "case_id": "CASE_TX_903",
        "patient_name": "David Wei Chen",
        "mrn": "MRN-672190",
        "dob": "1982-08-19",
        "preferred_language": "English",
        "phone": "+1-214-555-0451",
        "zip_code": "75215",
        "income_fpl_percent": 160,
        "medicaid_enrolled": True,
        "clinical_diagnosis": "Severe Persistent Asthma with frequent exacerbations, Chronic Sinusitis",
        "doctor_name": "Dr. Emily Tran, MD (Pulmonology)",
        "visit_date": "2026-08-25",
        "unstructured_note": """
PULMONOLOGY CONSULTATION NOTE:
Patient: David Wei Chen | MRN: 672190 | DOB: 08/19/1982 | Phone: (214) 555-0451
Address: 2901 South Blvd, Dallas, TX 75215

SUBJECTIVE:
David is a 44-year-old male with severe persistent asthma presenting following an ER visit 4 days ago requiring nebulizers and oral dexamethasone. He reports nocturnal awakenings 5-6 nights per week with severe wheezing. He takes his Dulera inhaler and Montelukast consistently. Environmental history reveals severe black mold and persistent water leak in the ceiling of his rental apartment. The landlord has refused repairs, and patient received a 30-day lease termination notice after filing complaints. Patient is deeply distressed about imminent housing loss and unavoidable mold allergen exposure.

OBJECTIVE:
SPO2: 95% on room air. Expiratory wheezes present bilaterally. Peak flow: 320 L/min (predicted 580 L/min).

ASSESSMENT:
1. Uncontrolled severe asthma exacerbated by continuous domestic black mold inhalation.
2. Inadequate housing and environmental hazard (Z59.0 / Z59.1).
3. Medical need for emergency environmental remediation and housing advocacy to avert critical airway compromise.
        """,
        "ground_truth_sdoh": {
            "category": "Housing & Environmental Insecurity",
            "icd10_z_code": "Z59.0",
            "urgency": "High",
            "recommended_action": "Emergency environmental weatherization/remediation and tenant advocacy"
        }
    }
]
