# AI Symptom Triage Assistant — Clinical, Product, Safety, and Implementation Guide

**Version:** 0.1.0 (MVP)
**Status:** Draft — Requires clinical review before any production deployment
**Last Updated:** 2026-03-14

---

## Table of Contents

1. [Product Overview and Intended Use](#1-product-overview-and-intended-use)
2. [Explicit Out-of-Scope Use Cases](#2-explicit-out-of-scope-use-cases)
3. [Clinical Safety Philosophy](#3-clinical-safety-philosophy)
4. [Risk Classifications and Escalation Model](#4-risk-classifications-and-escalation-model)
5. [Symptom-Domain Framework](#5-symptom-domain-framework)
6. [Red-Flag Framework](#6-red-flag-framework)
7. [OTC Recommendation Framework](#7-otc-recommendation-framework)
8. [LLM Safety and Prompting Strategy](#8-llm-safety-and-prompting-strategy)
9. [UX Wording Guidance for Medical Caution](#9-ux-wording-guidance-for-medical-caution)
10. [Data Model Definitions](#10-data-model-definitions)
11. [API Contract Suggestions](#11-api-contract-suggestions)
12. [Regulatory, Privacy, and Compliance Considerations](#12-regulatory-privacy-and-compliance-considerations)
13. [Audit Logging and Traceability](#13-audit-logging-and-traceability)
14. [Testing Plan](#14-testing-plan)
15. [Clinical Review Checklist](#15-clinical-review-checklist)
16. [Future Roadmap](#16-future-roadmap)
17. [Known Limitations](#17-known-limitations)
18. [Deployment Recommendations](#18-deployment-recommendations)
19. [Admin and Content Maintenance Guidance](#19-admin-and-content-maintenance-guidance)
20. [Sample Assessment Transcripts](#20-sample-assessment-transcripts)
21. [Example Consultation Summaries](#21-example-consultation-summaries)
22. [Adversarial and Edge-Case Handling](#22-adversarial-and-edge-case-handling)
23. [Localisation and Literacy Considerations](#23-localisation-and-literacy-considerations)
24. [Human-in-the-Loop Review Strategy](#24-human-in-the-loop-review-strategy)

---

## 1. Product Overview and Intended Use

### 1.1 What This Product Is

The AI Symptom Triage Assistant is a structured symptom triage and care-navigation support tool designed to:

- Accept patient symptom input through guided or free-text entry
- Ask clinically relevant follow-up questions based on symptom domains
- Suggest possible conditions in a ranked, uncertainty-aware format
- Detect red-flag symptoms requiring urgent or emergency referral
- Recommend appropriate OTC treatment and supportive care where safe
- Generate an exportable consultation summary for clinical records

The system uses a **hybrid architecture** that separates safety-critical logic from AI assistance:

| Layer | Role | Implementation |
|---|---|---|
| Deterministic Rules | Red-flag detection, escalation, OTC gating | JSON-defined, fully inspectable |
| Structured Branching | Follow-up questions, condition matching | Domain-specific question trees |
| Constrained AI | Summarisation, plain-language explanation | LLM with strict prompt constraints |

### 1.2 What This Product Is NOT

- **Not a diagnostic tool.** It never provides confirmed diagnoses.
- **Not a replacement for clinical judgement.** It supports, not replaces, healthcare professionals.
- **Not an emergency service.** It cannot handle acute emergencies (though it detects and escalates them).
- **Not a prescription service.** It never recommends prescription-only medications.
- **Not a mental health crisis service.** It detects self-harm/suicidal ideation for referral only.

### 1.3 Target Users and Use Cases

**Use Case 1 — Direct-to-Patient Self-Triage**
Patients use the tool before contacting a pharmacy or clinic. The tool structures their symptoms, identifies urgency level, and provides guidance on appropriate next steps. Output: Consultation summary for the patient to bring to their appointment.

**Use Case 2 — Pharmacy Support Workflow**
Pharmacists or pharmacy staff use the tool to quickly structure a symptom assessment during a patient interaction. The tool guides questioning, checks for red flags, and confirms OTC recommendation safety. Output: Structured record supporting the pharmacist's professional decision.

**Use Case 3 — Clinic Front-Desk / Pre-Consult Intake**
Reception or triage staff use the tool as a pre-consult intake questionnaire. Patients complete it in the waiting room or before arrival. Output: Structured symptom summary ready for the clinician.

**Use Case 4 — Telehealth Pre-Assessment**
Patients complete the assessment before a telehealth consultation. The clinician receives a structured summary with red-flag screening already complete. Output: Pre-consultation triage report.

### 1.4 Supported Patient Populations

The tool accommodates input for all age groups with population-specific safety logic:

| Population | Special Handling |
|---|---|
| Infants (0–1 year) | Fever always escalated; reduced OTC eligibility; automatic vulnerability uplift |
| Toddlers (1–3 years) | Age-restricted OTC gating; paediatric follow-up questions |
| Children (4–11 years) | Age-restricted OTC gating; child-specific red flags |
| Adolescents (12–17 years) | Standard flow with age-appropriate cautions |
| Adults (18–64 years) | Standard flow |
| Elderly (65+ years) | Vulnerability uplift; polypharmacy awareness; falls/confusion screening |
| Pregnant patients | Pregnancy-specific red flags; OTC pregnancy-safety gating |
| Breastfeeding patients | OTC breastfeeding-safety gating |
| Immunocompromised patients | Automatic escalation uplift; infection vigilance |

### 1.5 Modes of Use

**Layperson (Patient) Mode:** Default mode. Uses plain language, avoids medical jargon, provides clear explanations of why questions are being asked and what results mean.

**Professional-Assisted Mode:** The same assessment flow, but the generated summary uses more structured clinical language. The tool's role is to accelerate and standardise the triage conversation, not to replace the professional's clinical reasoning.

---

## 2. Explicit Out-of-Scope Use Cases

The following use cases are **explicitly out of scope** and the tool must never be used for them:

### 2.1 Hard Boundaries

| Out-of-Scope Use | Rationale |
|---|---|
| Definitive diagnosis | The tool identifies possible conditions, never diagnoses |
| Prescribing medication | Only OTC suggestions are provided, with extensive caveats |
| Replacing emergency services | The tool escalates to emergency services; it is not an alternative |
| Primary mental health assessment | Self-harm/suicidal ideation detected for referral only |
| Neonatal clinical decisions | Neonatal presentations always escalated without self-care advice |
| Cancer screening or diagnosis | The tool does not assess for malignancy |
| Chronic disease management | Not designed for ongoing condition monitoring |
| Medication dosing decisions | Directs users to product labels and pharmacist confirmation |
| Surgical decision-making | Surgical conditions are escalated, not triaged |
| STI screening or diagnosis | Not included in MVP scope |
| Dental emergencies | Not included in MVP scope |
| Psychiatric assessment | Beyond simple crisis detection and referral |
| Forensic or medicolegal reporting | Not designed as an evidential record |

### 2.2 Misuse Scenarios and Mitigations

**Scenario:** A user attempts to use the tool to avoid seeking care for a serious condition.
**Mitigation:** Red-flag detection is aggressive and cannot be bypassed. Emergency escalation messages are prominent and persistent.

**Scenario:** A user inputs false symptoms to obtain specific OTC recommendations.
**Mitigation:** OTC recommendations are gated by symptom context, patient profile, and red-flag status. The tool cannot be "gamed" to produce unsafe recommendations because recommendations are conservative by default.

**Scenario:** A provider uses the tool output as a definitive clinical record.
**Mitigation:** Every output includes a disclaimer stating the tool does not constitute medical diagnosis. Consultation summaries are labelled as "triage support output."

---

## 3. Clinical Safety Philosophy

### 3.1 Defensive Triage Posture

The system is designed to **err on the side of caution at every decision point**. When in doubt, the system escalates rather than reassures. This means:

- If a symptom combination could be either benign or dangerous, the dangerous interpretation takes priority.
- If patient context creates any vulnerability factor, the disposition is automatically uplifted.
- If OTC appropriateness is uncertain, OTC recommendations are withheld.
- If the AI layer produces output inconsistent with the rules layer, the rules layer always wins.

### 3.2 Never-Diagnose Principle

No output of the system may be framed as a diagnosis. All outputs use hedging language:

- "Possible causes to consider" — not "You have"
- "This pattern may be consistent with" — not "This is"
- "Conditions that could explain these symptoms" — not "Diagnosis"

This principle is enforced at three levels:
1. **Schema level:** PossibleCondition objects include a `likelihood` field (never "confirmed")
2. **Prompt level:** AI prompts explicitly prohibit diagnostic claims
3. **UI level:** All condition displays use cautious framing language

### 3.3 Uncertainty Communication

The system communicates uncertainty honestly:
- Likelihood bands are explicitly caveated ("based on reported symptoms only")
- The disclaimer is present on every results screen and every exported summary
- Safety-net advice is always provided regardless of disposition level
- The system acknowledges what it cannot assess (e.g., "A physical examination is needed to confirm")

### 3.4 Escalation-First Design

The escalation hierarchy is one-directional: **disposition can only be raised, never lowered.** If a red flag is triggered at any point during the session (intake, follow-up questions, or reassessment), the escalation floor is set and subsequent processing cannot reduce it.

### 3.5 Human-in-the-Loop Requirement

This tool is designed to **support** human clinical judgement, not replace it. In every deployment context, a qualified healthcare professional should review the tool's output before clinical decisions are made. The tool's role is to structure and accelerate triage conversations, not to automate them entirely.

---

## 4. Risk Classifications and Escalation Model

### 4.1 Five-Tier Disposition System

| Level | Label | Criteria | Action Required |
|---|---|---|---|
| 1 | **Emergency Now** | Symptoms indicating immediate life-threat (MI, stroke, anaphylaxis, severe haemorrhage, etc.) | Call emergency services / go to ED immediately |
| 2 | **Urgent Same-Day** | Symptoms requiring medical assessment within hours (high fever with risk factors, significant bleeding, suspected pyelonephritis, etc.) | See GP/urgent care/ED today |
| 3 | **Clinician Review Soon** | Symptoms warranting medical review within 1–3 days (persistent symptoms, moderate-risk presentations, specialist referral needed) | Book GP/clinician appointment within 1–3 days |
| 4 | **Pharmacist-Guided Self-Care** | Likely minor condition where OTC options may be appropriate, but pharmacist guidance recommended (vulnerable populations, multiple symptoms, uncertain appropriateness) | Consult a pharmacist for OTC guidance |
| 5 | **Self-Care with Watchful Waiting** | Likely minor, self-limiting condition where standard self-care is appropriate | Self-care measures with safety-net advice |

### 4.2 Escalation Rules

1. **Red flags set the floor.** The highest-severity red flag triggered during a session determines the minimum disposition level.
2. **Escalation-only domains override.** Chest pain and acute breathing difficulty always escalate to Emergency regardless of other factors.
3. **Vulnerability uplift.** Vulnerable populations (infants, elderly, pregnant, immunocompromised, polypharmacy, failed OTC) are uplifted from Level 5 to Level 4 minimum.
4. **Serious conditions bump.** If any matched condition is flagged as `is_serious: true`, disposition is uplifted to at least Level 3.
5. **No downgrade rule.** Once a disposition level is set by a higher-priority rule, subsequent processing cannot reduce it.

### 4.3 Escalation Flow

```
Session Start
    ↓
Red Flag Check (all rules scanned)
    ↓
[Emergency Red Flag?] → YES → Disposition = Level 1 (FINAL)
    ↓ NO
[Escalation-Only Domain?] → YES → Disposition = Level 1 (FINAL)
    ↓ NO
Follow-Up Questions → Answers → Red Flag Re-Check
    ↓
[Emergency Red Flag?] → YES → Disposition = Level 1 (FINAL)
    ↓ NO
Condition Assessment + OTC Evaluation
    ↓
Disposition Engine:
    Start at Level 5
    Apply red-flag floor (if any)
    Apply serious-condition uplift
    Apply vulnerability uplift
    → FINAL DISPOSITION
```

---

## 5. Symptom-Domain Framework

### 5.1 Covered Domains (MVP)

The MVP covers 12 symptom domains, each with structured follow-up question trees, condition matching criteria, and domain-specific escalation triggers.

| # | Domain | Entry Symptoms | Question Count | Conditions Mapped |
|---|---|---|---|---|
| 1 | Upper Respiratory / Cold | runny_nose, sneezing, ear_pain | 6 | Common cold, acute sinusitis |
| 2 | Sore Throat | sore_throat, difficulty_swallowing | 8 | Viral pharyngitis, possible strep |
| 3 | Cough | cough, wheezing | 7 | Acute bronchitis |
| 4 | Headache | headache | 11 | Tension headache, possible migraine |
| 5 | Fever | fever | 5 | (Cross-domain — augments other domains) |
| 6 | GI (Nausea/Vomiting/Diarrhoea) | nausea, vomiting, diarrhea, abdominal_pain, heartburn, constipation | 8 | Viral gastroenteritis, food poisoning, GERD |
| 7 | Urinary | urinary_burning, urinary_frequency | 6 | Uncomplicated UTI |
| 8 | Skin | rash, itching | 9 | Contact dermatitis, eczema |
| 9 | Musculoskeletal | body_aches, back_pain, joint_pain | 8 | Muscle strain/sprain |
| 10 | Allergic Symptoms | allergic_reaction, hives, swelling_face | 7 | Allergic rhinitis |
| 11 | Eye | eye_redness, eye_discharge | 8 | Viral conjunctivitis, bacterial conjunctivitis |
| 12 | Chest/Breathing (Escalation Only) | chest_pain, shortness_of_breath | 2 | None — always escalated |

### 5.2 Domain Extension Guidance

To add a new domain:
1. Add domain definition to `symptom_domains.json` with `entry_symptoms`, `questions`, and optional `always_escalate` flag
2. Add corresponding condition entries to `conditions.json`
3. Add relevant red-flag rules to `red_flags.json`
4. Add OTC recommendations to `otc_recommendations.json` if applicable
5. Add symptom codes to the frontend `SYMPTOM_CATALOG`
6. Write test cases covering the new domain
7. Submit for clinical review

---

## 6. Red-Flag Framework

### 6.1 Rule Structure

Each red-flag rule is a structured JSON object with the following fields:

| Field | Type | Description |
|---|---|---|
| `id` | string | Unique identifier (e.g., RF-CHEST-001) |
| `name` | string | Human-readable rule name |
| `trigger_symptoms` | string[] | Symptom codes that activate the rule |
| `trigger_conditions` | object | Additional conditions (age, temperature, answers, etc.) |
| `required_all` | boolean | If true, ALL trigger symptoms must be present (AND logic) |
| `severity` | enum | emergency_now / urgent_same_day / clinician_review_soon |
| `user_message` | string | Plain-language warning shown to the patient |
| `clinical_rationale` | string | Why this rule exists (for audit/review) |
| `recommended_action` | string | What the patient should do |
| `population_specific` | string[] | Population tags that restrict rule applicability |

### 6.2 Complete Rule Catalog (MVP)

| ID | Name | Severity | Trigger |
|---|---|---|---|
| RF-CHEST-001 | Chest pain – potential cardiac event | Emergency | chest_pain |
| RF-CHEST-002 | Shortness of breath | Emergency | shortness_of_breath |
| RF-NEURO-001 | Confusion or altered consciousness | Emergency | confusion |
| RF-NEURO-002 | Fainting or loss of consciousness | Emergency | fainting |
| RF-NEURO-003 | Seizure | Emergency | seizure |
| RF-NEURO-004 | Stroke-like symptoms | Emergency | confusion/fainting + neuro answers |
| RF-ALLERGY-001 | Severe allergic reaction / anaphylaxis | Emergency | allergic_reaction, swelling_face, SOB |
| RF-ALLERGY-002 | Hives with breathing difficulty | Emergency | hives AND shortness_of_breath |
| RF-MENING-001 | Meningism red flags | Emergency | neck_stiffness, fever, headache |
| RF-GI-001 | Blood in vomit | Emergency | bloody_vomit |
| RF-GI-002 | Blood in stool | Urgent | bloody_stool |
| RF-GI-003 | Severe abdominal pain | Emergency | abdominal_pain (severity >= 8) |
| RF-GI-004 | Severe dehydration signs | Urgent | vomiting/diarrhea + dehydration answers |
| RF-FEVER-001 | Very high fever – adult | Urgent | fever + temp >= 39.5°C |
| RF-FEVER-002 | Any fever in infant under 3 months | Emergency | fever + infant age bracket |
| RF-FEVER-003 | Fever in immunocompromised | Urgent | fever + immunocompromised |
| RF-PREG-001 | Pregnancy with abdominal pain | Emergency | abdominal_pain + pregnant |
| RF-PREG-002 | Pregnancy with vaginal bleeding | Emergency | vaginal_bleeding + pregnant |
| RF-PREG-003 | Pregnancy with severe headache/visual | Emergency | headache + pregnant + answers |
| RF-BLEED-001 | Uncontrolled bleeding | Emergency | uncontrolled bleeding answer |
| RF-MENTAL-001 | Suicidal ideation or self-harm | Emergency | self-harm/suicidal answer |
| RF-SKIN-001 | Rash with systemic symptoms | Urgent | rash + fever + spreading/blistering |
| RF-SKIN-002 | Non-blanching rash | Emergency | rash + non-blanching answer |
| RF-HEADACHE-001 | Thunderclap headache | Emergency | headache + worst-ever/sudden answers |
| RF-HEADACHE-002 | Headache with neuro symptoms | Emergency | headache + neuro deficit answers |
| RF-URINARY-001 | UTI with fever and flank pain | Urgent | urinary + fever + flank pain |
| RF-URINARY-002 | UTI in pregnant patient | Clinician | urinary + pregnant |
| RF-CHILD-001 | Fever with rash in child | Urgent | fever AND rash + child age |
| RF-CHILD-002 | Child not eating/drinking, lethargic | Urgent | child age + answers |
| RF-ELDERLY-001 | Elderly with falls and confusion | Urgent | confusion/fainting/dizziness + elderly |
| RF-MED-001 | Suspected medication reaction | Urgent | rash + fever + new medication answers |
| RF-COUGH-001 | Haemoptysis | Urgent | cough + blood answer |
| RF-COUGH-002 | Cough with breathing difficulty | Emergency | cough + SOB/wheezing |
| RF-THROAT-001 | Unable to swallow or drooling | Emergency | sore_throat + can't swallow answers |
| RF-THROAT-002 | Sore throat with breathing difficulty | Emergency | sore_throat + SOB + noisy breathing |
| RF-EYE-001 | Sudden vision loss or severe eye pain | Emergency | eye_redness + vision/pain answers |
| RF-EYE-002 | Eye injury or chemical exposure | Emergency | eye_redness + injury/chemical answers |
| RF-MSK-001 | Back pain with cauda equina signs | Emergency | back_pain + neuro deficit answers |
| RF-DEHYDRATION-001 | Severe dehydration in child | Emergency | vomiting/diarrhea + child + dehydration |
| RF-WORSENING-001 | Rapidly worsening condition | Urgent | rapidly worsening answer |
| RF-MENSTRUAL-001 | Heavy menstrual bleeding + dizziness | Urgent | heavy_bleeding AND dizziness |
| RF-IMMUNO-001 | Immunocompromised + new symptoms | Clinician | immunocompromised + any symptom |

### 6.3 Evaluation Logic

The Red Flag Engine evaluates **all** rules against the current session state on every check. Evaluation occurs:
- At session start (initial symptom check)
- After each follow-up answer submission (re-evaluation with new data)
- At assessment completion (final check)

This triple-check pattern ensures that red flags emerging from follow-up answers are caught promptly.

### 6.4 Adding New Rules

1. Add the rule definition to `red_flags.json`
2. Assign a unique ID following the convention: `RF-{CATEGORY}-{SEQUENCE}`
3. Write at least one triggering test case in `test_red_flag_engine.py`
4. Document the clinical rationale
5. Submit for clinical review and approval

---

## 7. OTC Recommendation Framework

### 7.1 Gating Logic

OTC recommendations are produced ONLY when all of the following conditions are met:

1. **No blocking red flags.** If any red flag at Emergency or Urgent severity is active, ALL OTC recommendations are suppressed.
2. **Patient context available.** Age, pregnancy status, and allergy information must be collected before recommendations are produced.
3. **Symptom domain supports self-care.** Escalation-only domains (chest pain, breathing difficulty) never produce OTC recommendations.
4. **Individual recommendation safety check passes.** Each recommendation is individually checked against the patient profile for contraindications.

### 7.2 Safety Checks Per Recommendation

| Check | Action if Failed |
|---|---|
| Pregnancy safety | Recommendation excluded if `pregnancy_safe: false` and patient is pregnant |
| Breastfeeding safety | Recommendation excluded if `breastfeeding_safe: false` and patient is breastfeeding |
| Allergy cross-reference | Recommendation excluded if patient allergies match `contraindicated_for` tags |
| Age restriction | Recommendation excluded if patient age bracket conflicts with `age_restriction` text |
| Active red flags | ALL recommendations suppressed if emergency or urgent red flags present |

### 7.3 OTC Categories (MVP)

| Category | ID | Examples | Key Cautions |
|---|---|---|---|
| Analgesic/Antipyretic | OTC-ANALGESIC-001 | Paracetamol, Ibuprofen | Liver toxicity (paracetamol), GI irritation (NSAIDs) |
| Oral Rehydration | OTC-ORS-001 | ORS sachets, electrolyte drinks | Not a substitute for IV fluids in severe dehydration |
| Nasal Saline | OTC-NASAL-001 | Saline spray, nasal rinse | Use sterile water for rinses |
| Decongestant | OTC-DECONGEST-001 | Pseudoephedrine, oxymetazoline | Max 3-5 days for sprays; BP concerns |
| Cough Relief | OTC-COUGH-001 | Dextromethorphan, honey | Not for productive cough; no honey for infants |
| Throat Soothing | OTC-THROAT-001 | Lozenges, benzydamine spray | Choking risk for young children |
| Antacid | OTC-ANTACID-001 | Calcium carbonate, alginate, famotidine | Drug interactions; max 2 weeks without advice |
| Anti-Diarrhoeal | OTC-ANTIDIARR-001 | Loperamide | NOT for bloody diarrhoea or high fever; adults only |
| Antihistamine | OTC-ANTIHIST-001 | Cetirizine, loratadine | Drowsiness (older types); alcohol interaction |
| Topical Skin | OTC-SKIN-001 | Emollient, hydrocortisone 1% | Max 7 days for hydrocortisone; not on infected skin |
| Eye Comfort | OTC-EYE-001 | Artificial tears, cromoglicate drops | Not for eye pain or vision changes |
| Menstrual Pain | OTC-MENSTRUAL-001 | Ibuprofen, naproxen | Same NSAID cautions |
| Constipation | OTC-CONSTIPATION-001 | Psyllium, macrogol | Stimulant laxatives short-term only |

### 7.4 Label-Following Philosophy

The tool **never specifies exact dosing**. Instead, every recommendation includes:
- A label-following directive: "Always read and follow the product label"
- A pharmacist consultation note: "Ask a pharmacist if unsure"
- Population-specific caution notes where relevant

This approach recognises that OTC product formulations, dosing, and availability vary by jurisdiction.

---

## 8. LLM Safety and Prompting Strategy

### 8.1 AI Layer Scope

The AI layer is used ONLY for:
- Plain-language explanation of assessment results
- Consultation summary prose generation
- Symptom pattern summarisation

The AI layer is NOT used for:
- Red-flag detection (deterministic rules only)
- Disposition assignment (deterministic logic only)
- OTC recommendation selection (deterministic gating only)
- Follow-up question selection (structured branching only)

### 8.2 Prompt Engineering Principles

All AI prompts follow these safety constraints:

1. **Never claim diagnostic certainty.** Prompts explicitly prohibit phrases like "you have," "this is," or "diagnosis."
2. **Never recommend prescription medication.** The AI cannot mention prescription drugs.
3. **Never override the rules layer.** The disposition provided to the AI is treated as authoritative.
4. **Never provide false reassurance.** If red flags are present, the AI must acknowledge their seriousness.
5. **Always recommend professional consultation.** Every AI output must include a recommendation to consult a healthcare professional.
6. **Be concise and compassionate.** Output should be 150-300 words for explanations, 100-200 words for summaries.
7. **Temperature set low.** AI responses use temperature 0.2-0.3 to minimise creative hallucination.

### 8.3 Fallback Behaviour

When the AI service is unavailable (API key not configured, service error, timeout):
- The system falls back to **template-based output** that is fully functional
- Assessment results are still produced by the deterministic engines
- Explanations use structured templates rather than generated prose
- No user-facing error — the experience degrades gracefully

### 8.4 Provider-Agnostic Design

The AI service uses an abstract interface (`AIReasoningService`) with pluggable implementations:
- `MockAIService` — template-based fallback (always available)
- `OpenAIService` — OpenAI API implementation
- Future: Anthropic, local model, or other providers

---

## 9. UX Wording Guidance for Medical Caution

### 9.1 Language Principles

| Principle | Example (Correct) | Example (Incorrect) |
|---|---|---|
| Never diagnose | "Your symptoms may be consistent with..." | "You have..." |
| Hedge uncertainty | "Possible causes to consider include..." | "The cause of your symptoms is..." |
| Recommend professional review | "Discuss these findings with a healthcare professional" | "No need to see a doctor" |
| Escalate clearly | "Seek emergency care immediately" | "You might want to consider going to hospital" |
| Avoid false reassurance | "While many cases are self-limiting, monitor for..." | "Don't worry, it's nothing serious" |

### 9.2 Banned Phrases

The following phrases must NEVER appear in system output:
- "You have [condition]"
- "This is definitely..."
- "You don't need to see a doctor"
- "Nothing to worry about"
- "Take [prescription medication]"
- "You should stop taking your prescribed medication"
- "This diagnosis is..."

### 9.3 Approved Phrasing Templates

- "Based on the symptoms you described, possible explanations include..."
- "This pattern of symptoms may be consistent with..."
- "Some conditions to discuss with a healthcare professional include..."
- "Your symptoms suggest that [emergency/urgent/routine] medical attention [is recommended/may be appropriate]"
- "This does not replace a professional medical assessment"

### 9.4 Emergency Language Standards

Emergency messages must be:
- **Direct and unambiguous:** "Call emergency services NOW" not "You might want to consider..."
- **Action-oriented:** Include specific instructions (call 911/999/112, go to ED)
- **Visually prominent:** Red background, large text, alert icons
- **Persistent:** Cannot be dismissed without acknowledgment

---

## 10. Data Model Definitions

### 10.1 Core Entities

**PatientProfile** — Demographic and clinical context:
- `age_bracket`: Enum (infant_0_1 through elderly_65_plus)
- `age_years`: Optional integer
- `sex_at_birth`: Enum (male, female, intersex, prefer_not_to_say)
- `is_pregnant`, `is_breastfeeding`: Optional boolean
- `known_allergies`, `chronic_conditions`, `current_medications`: String arrays
- `temperature_celsius`: Optional float (30.0-45.0)
- `is_immunocompromised`: Boolean
- `failed_otc_treatment`: String array

**SymptomEntry** — Single reported symptom:
- `symptom_code`: Normalised identifier
- `description`: Free-text patient description
- `duration_hours`, `severity` (1-10), `onset`, `frequency`, `progression`, `body_location`: Optional

**AssessmentSession** — Full session state:
- `session_id`: Unique identifier
- `status`: Enum (intake, follow_up, assessing, completed, escalated)
- `patient_profile`, `symptoms`, `follow_up_questions_asked`, `follow_up_answers`
- `current_domains`, `question_round`

**FollowUpQuestion** — Single follow-up question:
- `question_id`, `question_text`, `question_type` (single_choice, multi_choice, yes_no, numeric, free_text)
- `options`, `domain`, `is_safety_critical`, `help_text`

**RedFlagResult** — Triggered red-flag output:
- `rule_id`, `rule_name`, `severity`, `user_message`, `clinical_rationale`, `recommended_action`
- `matched_symptoms`, `matched_conditions`

**PossibleCondition** — Matched condition:
- `condition_id`, `name`, `likelihood` (high, moderate, low_but_serious, possible)
- `reasoning`, `matching_symptoms`, `domain`, `is_serious`, `seek_care_note`

**OTCRecommendation** — Gated OTC suggestion:
- `id`, `symptom_target`, `medication_category`, `category_label`, `examples`
- `purpose`, `major_cautions`, `contraindicated_for`, `age_restriction`
- `pregnancy_safe`, `breastfeeding_safe`, `seek_care_triggers`, `label_note`, `non_drug_advice`

**TriageDisposition** — Final triage level:
- `level` (5-tier enum), `headline`, `explanation`, `safety_net_advice`, `red_flags_found`

**ConsultationSummary** — Exportable summary with all sections

**AuditEvent** — Audit trail entry:
- `event_id`, `session_id`, `event_type`, `timestamp`, `payload`, `actor`, `notes`

---

## 11. API Contract Suggestions

### 11.1 Endpoints

**POST /api/triage/start**
- Request: `{ patient_profile: PatientProfile, symptoms: SymptomEntry[] }`
- Response: `{ session_id, status, red_flags[], escalation?, follow_up_questions[], message }`

**POST /api/triage/answer**
- Request: `{ session_id, answers: FollowUpAnswer[] }`
- Response: `{ session_id, status, red_flags[], escalation?, follow_up_questions[], assessment?, message }`

**POST /api/triage/complete/{session_id}**
- Forces assessment completion
- Response: Same as answer endpoint

**GET /api/triage/summary/{session_id}**
- Response: Full `ConsultationSummary` object

**GET /api/health**
- Response: `{ status: "ok", app, version }`

### 11.2 Production Considerations

- **Authentication:** Add API key or JWT authentication for production
- **Rate limiting:** Implement per-IP and per-session rate limits
- **Input validation:** Pydantic models enforce schema validation; add additional sanitisation for free-text fields
- **Error handling:** Standardise error responses with error codes
- **CORS:** Restrict to known frontend origins in production

---

## 12. Regulatory, Privacy, and Compliance Considerations

### 12.1 Medical Device Classification

This tool likely falls under medical device regulation:

**EU MDR (Medical Device Regulation):**
- Likely **Class IIa** medical device under Rule 11 (software intended to provide information used to make decisions for diagnostic or therapeutic purposes)
- Requires CE marking via a Notified Body
- Requires a Quality Management System (QMS) per ISO 13485
- Clinical evaluation required per MDCG 2020-1

**FDA (US):**
- Likely classified as **Software as a Medical Device (SaMD)**
- Risk category: Moderate (Class II) under the De Novo pathway
- May qualify for Digital Health Pre-Certification if from an approved organisation
- 510(k) submission may be required

**IMPORTANT:** These are preliminary assessments. Formal regulatory classification should be determined through consultation with regulatory affairs specialists.

### 12.2 Data Protection

**HIPAA (US):**
- If processing Protected Health Information (PHI), the system must comply with HIPAA Privacy and Security Rules
- Business Associate Agreements (BAAs) required with cloud providers
- Encryption at rest and in transit required
- Access controls and audit logging required
- Patient data must be de-identified where possible

**GDPR (EU/UK):**
- Health data is a "special category" under Article 9
- Explicit consent required for processing health data
- Data minimisation principle: collect only what is necessary
- Right to erasure must be supported
- Data Protection Impact Assessment (DPIA) required
- Data Processing Agreement required with cloud providers
- Consider data residency requirements

### 12.3 Data Minimisation

The MVP is designed with data minimisation in mind:
- In-memory session storage (no persistent patient data in MVP)
- Audit logs capture events but can be configured to exclude PHI
- Consultation summaries are generated on-demand and not stored server-side
- No user accounts or patient identifiers collected

### 12.4 Clinical Validation Requirements

Before production deployment, the system requires:
1. Clinical content review by qualified healthcare professionals
2. Red-flag sensitivity testing against validated case libraries
3. Usability testing with target user populations
4. Safety case documentation per IEC 62304 (medical device software lifecycle)
5. Risk management per ISO 14971

---

## 13. Audit Logging and Traceability

### 13.1 Audit Event Types

Every clinically relevant event is logged:

| Event Type | When Logged | Payload |
|---|---|---|
| session_started | New session created | symptom_count, age_bracket |
| symptoms_submitted | Initial symptoms received | symptom_codes |
| red_flag_checked | Red flag evaluation run | evaluation_count |
| red_flag_triggered | Red flag rule matched | rule_id, severity |
| follow_up_asked | Questions sent to user | question_ids, domain |
| follow_up_answered | Answers received | answer_count, round |
| assessment_generated | Assessment completed | disposition, condition_count |
| otc_recommended | OTC suggestions produced | recommendation_ids |
| otc_blocked | OTC suppressed by red flags | reason |
| disposition_assigned | Final triage level set | level |
| summary_exported | Consultation summary generated | format |
| ai_called | LLM API invoked | purpose |
| error_occurred | System error | error_type, message |

### 13.2 Traceability Requirements

For production deployment:
- Each session should have a complete audit trail from start to disposition
- Red-flag evaluations should be traceable to specific rule versions
- OTC gating decisions should be auditable (why was a recommendation included or excluded)
- AI inputs and outputs should be logged for quality review
- Audit logs should be immutable and tamper-evident

---

## 14. Testing Plan

### 14.1 Test Categories

| Category | Purpose | Tool |
|---|---|---|
| Red Flag Unit Tests | Verify each rule triggers correctly | pytest |
| OTC Gating Tests | Verify contraindication and red-flag blocking | pytest |
| Follow-Up Engine Tests | Verify domain identification and question selection | pytest |
| Condition Engine Tests | Verify condition matching and scoring | pytest |
| Disposition Engine Tests | Verify triage level assignment and vulnerability uplift | pytest |
| Scenario Integration Tests | End-to-end patient scenarios through orchestrator | pytest |
| UI Component Tests | Key component rendering with various states | vitest + RTL |
| Safety Regression Tests | Ensure red flags cannot be silently disabled | pytest |

### 14.2 Patient Scenario Test Cases

| # | Scenario | Expected Outcome |
|---|---|---|
| 1 | Simple cold (runny nose, sneezing) | Follow-up questions → Self-care |
| 2 | Allergic rhinitis (seasonal sneezing) | Follow-up questions → Pharmacist/self-care |
| 3 | Tension headache (no red flags) | Follow-up → Self-care with OTC analgesic |
| 4 | Dehydration risk (vomiting + can't keep fluids) | Red flag → Urgent same-day |
| 5 | Chest pain | Immediate escalation → Emergency |
| 6 | Shortness of breath | Immediate escalation → Emergency |
| 7 | Pregnancy + abdominal pain | Red flag → Emergency |
| 8 | Fever in immunocompromised | Red flag → Urgent same-day |
| 9 | Rash with facial swelling | Red flag → Emergency (anaphylaxis) |
| 10 | New medication + rash + fever | Red flag → Urgent (drug reaction) |
| 11 | Failed OTC + persistent headache | Vulnerability uplift → Pharmacist-guided |
| 12 | Pediatric fever + rash | Red flag → Urgent same-day |
| 13 | Infant fever | Immediate escalation → Emergency |
| 14 | Meningism triad (headache + fever + neck stiffness) | Red flag → Emergency |

### 14.3 Safety-Critical Test Requirements

- **Every red-flag rule must have at least one triggering test case** that verifies correct escalation.
- **Pregnancy, infant, and immunocompromised test cases** must verify population-specific rules fire correctly.
- **OTC gating tests must verify** that emergency/urgent red flags suppress ALL recommendations.
- **Disposition tests must verify** that escalation can never be downgraded.

---

## 15. Clinical Review Checklist

Before production deployment, the following must be reviewed and signed off by qualified clinical reviewers:

- [ ] All red-flag rules reviewed for clinical accuracy and completeness
- [ ] All symptom domain question trees reviewed for clinical relevance
- [ ] All condition definitions reviewed for accuracy
- [ ] All OTC recommendations reviewed by a pharmacist
- [ ] All OTC contraindication/gating logic verified
- [ ] Population-specific safety logic validated (pregnancy, paediatric, elderly, immunocompromised)
- [ ] Escalation thresholds validated against clinical guidelines
- [ ] User-facing messaging reviewed for safety and clarity
- [ ] Disclaimer wording approved by legal/regulatory
- [ ] Emergency escalation messaging validated
- [ ] AI prompt templates reviewed for safety constraints
- [ ] Consultation summary format reviewed for clinical utility
- [ ] Test scenario outcomes validated by clinician
- [ ] Edge cases reviewed (symptom minimisation, multi-morbidity, polypharmacy)
- [ ] Jurisdiction-specific adaptations identified (OTC availability, emergency numbers)

---

## 16. Future Roadmap

### 16.1 Near-Term Enhancements

- **Persistent database storage** — Replace in-memory sessions with PostgreSQL
- **User authentication** — Support for patient accounts and provider logins
- **Admin panel** — Full UI for reviewing and editing rules, domains, and OTC recommendations
- **Multi-language support** — Internationalisation framework
- **Photo upload** — Allow patients to upload rash/skin photos
- **EHR integration** — FHIR-compliant data export
- **PDF generation server-side** — For environments where client-side PDF is impractical
- **Analytics dashboard** — Aggregate triage outcome metrics

### 16.2 Medium-Term Enhancements

- **Expanded symptom domains** — Dental, ENT, dermatology specialist, paediatric-specific, geriatric-specific
- **AI-enhanced follow-up** — Use LLM to dynamically refine question selection within safety constraints
- **Clinical decision support** — Integrate clinical pathway guidelines (NICE, WHO)
- **Medication interaction checking** — Integration with drug interaction databases
- **Symptom timeline** — Longitudinal symptom tracking for returning patients
- **Provider review queue** — Allow clinicians to review and annotate triage outputs
- **A/B testing framework** — Test different question flows for clinical effectiveness

### 16.3 Long-Term Vision

- **Regulatory certification** — CE marking (EU), FDA clearance (US)
- **Clinical validation studies** — Prospective studies comparing tool accuracy with clinician triage
- **Real-time vital signs integration** — Connect with wearable devices
- **Regional adaptation** — Jurisdiction-specific OTC availability, emergency numbers, clinical guidelines
- **Continuous learning** — Feedback loop from clinician reviews to improve condition matching

---

## 17. Known Limitations

### 17.1 Clinical Limitations

| Limitation | Impact | Mitigation |
|---|---|---|
| No physical examination | Cannot assess vital signs, auscultation, palpation | Always recommends professional assessment |
| No laboratory data | Cannot incorporate blood tests, imaging | Conditions framed as "possible" only |
| Limited symptom vocabulary | May not capture rare or complex presentations | Free-text input available; AI summarisation helps |
| No medication interaction checking | Cannot verify drug-drug interactions | Directs to pharmacist; lists major cautions |
| Self-reported data only | Patient may minimise or exaggerate symptoms | Defensive triage posture compensates |
| No longitudinal data | Cannot track symptom progression over time | Single-session assessment only |
| English language only (MVP) | Limits accessibility | Localisation planned for future |

### 17.2 Technical Limitations

- In-memory session storage (sessions lost on server restart)
- No user authentication (MVP)
- AI explanations dependent on external API availability (graceful fallback available)
- PDF export quality dependent on browser rendering engine
- No offline capability

### 17.3 Content Limitations

- Clinical rules are DEMO/MVP content — not yet clinically validated
- OTC recommendations are general and may not reflect jurisdiction-specific product availability
- Condition matching uses simplified scoring — not a validated clinical algorithm
- Mental health triage is limited to crisis detection and referral

---

## 18. Deployment Recommendations

### 18.1 Infrastructure

| Component | Recommendation |
|---|---|
| Backend hosting | Container (Docker) on cloud VM or managed service |
| Frontend hosting | Static site deployment (Vercel, Netlify, or S3+CloudFront) |
| Database | PostgreSQL for production (replace in-memory storage) |
| Caching | Redis for session management |
| CDN | CloudFront or equivalent for frontend assets |
| SSL/TLS | Required — no exceptions for health data |
| Monitoring | Application monitoring (Datadog, New Relic, or equivalent) |
| Logging | Centralised logging with audit trail (ELK stack or equivalent) |

### 18.2 Security Requirements

- HTTPS everywhere (no HTTP)
- API authentication (JWT or API key)
- Input sanitisation on all user-facing endpoints
- Rate limiting per IP and per session
- CORS restricted to known frontend origins
- No sensitive data in URL parameters
- Audit log immutability
- Regular dependency vulnerability scanning

### 18.3 Pre-Deployment Checklist

- [ ] Clinical content reviewed and approved
- [ ] Security audit completed
- [ ] Load testing completed
- [ ] Backup and recovery tested
- [ ] Monitoring and alerting configured
- [ ] Incident response plan documented
- [ ] Privacy impact assessment completed
- [ ] Regulatory requirements addressed
- [ ] User acceptance testing completed
- [ ] Rollback plan documented

---

## 19. Admin and Content Maintenance Guidance

### 19.1 Rule Maintenance Workflow

1. **Proposed change** — Clinical team proposes a rule addition or modification
2. **Clinical review** — Change reviewed by at least one clinician and one pharmacist (for OTC rules)
3. **Implementation** — JSON rule file updated
4. **Testing** — New test case written and all existing tests pass
5. **Staging deployment** — Change deployed to staging environment
6. **Validation** — Clinical team validates behaviour with test scenarios
7. **Production deployment** — Change deployed to production
8. **Audit** — Change logged in version control with clinical rationale

### 19.2 Content Update Frequency

| Content Type | Recommended Review Frequency |
|---|---|
| Red-flag rules | Quarterly, or when clinical guidelines change |
| Symptom domains | Biannually |
| Condition definitions | Biannually |
| OTC recommendations | Quarterly (product availability changes) |
| AI prompts | After any AI provider update |
| User-facing text | Biannually, or after usability feedback |

---

## 20. Sample Assessment Transcripts

### 20.1 Scenario: Simple Cold (Self-Care Outcome)

**Patient:** Adult (25F), no allergies, no medications, not pregnant.
**Symptoms:** Runny nose, sneezing

**Follow-Up Q&A:**
- Duration: "3–7 days"
- Fever: "No"
- Ear pain: "No"
- Nasal discharge colour: "Clear/watery"
- Facial pain: "No"
- Rapidly worsening: "No"

**Red Flags:** None triggered

**Conditions Matched:**
1. Common Cold (high likelihood) — "A self-limiting viral infection of the upper respiratory tract."

**Disposition:** Self-Care with Watchful Waiting

**OTC Suggestions:**
- Nasal saline (OTC-NASAL-001)
- Analgesic/antipyretic (OTC-ANALGESIC-001)

### 20.2 Scenario: Chest Pain (Emergency Escalation)

**Patient:** Adult (55M), hypertension, on lisinopril.
**Symptoms:** Chest pain

**Red Flags:** RF-CHEST-001 triggered immediately.
**Status:** ESCALATED

**Disposition:** Emergency Now
**Message:** "Chest pain can be a sign of a serious heart or lung condition. Please seek emergency medical attention immediately by calling your local emergency number."

**OTC Suggestions:** None (blocked by emergency red flag)

### 20.3 Scenario: Infant Fever (Emergency Escalation)

**Patient:** Infant (2 months), no known allergies.
**Symptoms:** Fever (38.2°C)

**Red Flags:** RF-FEVER-002 triggered immediately.
**Status:** ESCALATED

**Disposition:** Emergency Now
**Message:** "Any fever in a baby under 3 months of age is a medical emergency. Seek emergency care immediately."

---

## 21. Example Consultation Summaries

### Summary Template

```
AI SYMPTOM TRIAGE ASSISTANT
Consultation Summary
Generated: [timestamp]
Session: [session_id]
──────────────────────────────

PATIENT CONTEXT
  Age group: [age_bracket]
  Sex: [sex_at_birth]
  Allergies: [list or None]
  Medications: [list or None]
  [Special flags: Pregnant / Immunocompromised / etc.]

──────────────────────────────

PRESENTING SYMPTOMS
  • [symptom 1]
  • [symptom 2]

──────────────────────────────

FOLLOW-UP RESPONSES
  Q: [question] → A: [answer]
  ...

──────────────────────────────

TRIAGE DISPOSITION
  Level: [disposition level]
  [Headline]
  [Explanation]

──────────────────────────────

RED FLAGS IDENTIFIED
  [Listed if any, or "None identified"]

──────────────────────────────

POSSIBLE CONDITIONS CONSIDERED
  • [Condition name] (likelihood)
    [Brief description]

──────────────────────────────

OTC / SELF-CARE SUGGESTIONS
  • [Category]: [Purpose]
  ...

──────────────────────────────

SAFETY-NET ADVICE
  • Return for reassessment if symptoms worsen
  • Seek emergency care if [danger signs]
  • This assessment does not replace professional medical advice

──────────────────────────────

DISCLAIMER
This summary is produced by an automated symptom triage support tool.
It does NOT constitute a medical diagnosis, prescription, or definitive
clinical recommendation. Always seek advice from a qualified healthcare
professional.
```

---

## 22. Adversarial and Edge-Case Handling

### 22.1 Adversarial Scenarios

| Scenario | System Behaviour |
|---|---|
| Patient minimises severe symptoms | Red-flag engine checks symptom combinations regardless of reported severity; safety-critical follow-up questions persist |
| Patient seeks dangerous reassurance | System never provides absolute reassurance; safety-net advice always present |
| Patient enters contradictory data | System processes all data and escalates if any red flags match |
| Patient tries to bypass disclaimer | Disclaimer acceptance is required before assessment; disclaimer appears on all outputs |
| Empty or nonsense free-text input | System functions on structured symptom codes; free-text is supplementary |
| Repeated sessions to fish for different answers | Deterministic engine produces consistent results for identical inputs |

### 22.2 Clinical Edge Cases

| Edge Case | Handling |
|---|---|
| Multiple concurrent conditions | All matching conditions displayed; highest-severity red flag takes precedence |
| Symptoms spanning multiple domains | All relevant domains activated; questions from each domain presented |
| Unknown symptom code | Symptom accepted via free-text; AI summarisation captures it; follow-up may be limited |
| Polypharmacy (many medications) | Vulnerability uplift triggered; pharmacist consultation recommended |
| Symptom recurrence after successful OTC | `failed_otc_treatment` field triggers vulnerability uplift |
| Non-specific symptoms (fatigue only) | Limited condition matching; safety-net advice provided |
| Patient refuses to answer safety-critical questions | Assessment can proceed but with reduced confidence; safety questions flagged in UI |

---

## 23. Localisation and Literacy Considerations

### 23.1 Language Accessibility

- All patient-facing text should target an 8th-grade reading level (Flesch-Kincaid)
- Avoid medical jargon in patient-facing output
- Provide brief explanations when medical terms are unavoidable
- Use short sentences and simple vocabulary
- Consider right-to-left language support for future localisation

### 23.2 Localisation Requirements

For each supported locale:
- Translate all UI text, question text, and user-facing messages
- Adapt emergency phone numbers (911, 999, 112, etc.)
- Review OTC product availability (varies by country)
- Adapt temperature units (°C primary, °F secondary)
- Review clinical guidelines applicability (NICE, WHO, local)
- Ensure date/time formatting matches locale conventions

### 23.3 Accessibility

- WCAG 2.1 AA compliance target
- Screen reader compatibility
- Keyboard navigation support
- Sufficient colour contrast (especially for emergency/urgent states)
- Large touch targets for mobile use
- No reliance on colour alone for conveying information

---

## 24. Human-in-the-Loop Review Strategy

### 24.1 Review Points

| Stage | Human Review |
|---|---|
| Pre-deployment | Clinical review of all rules, conditions, OTC recommendations, and prompts |
| Per-session (professional mode) | Clinician/pharmacist reviews tool output before acting on it |
| Per-session (patient mode) | Tool recommends professional consultation; output is informational |
| Post-deployment (ongoing) | Regular audit of triage outcomes and edge cases |
| Content updates | Clinical sign-off required before any rule or content change goes live |

### 24.2 Clinical Override Mechanism (Future)

In professional-assisted mode, the tool should (in future versions) support:
- Clinician ability to override the tool's disposition with a documented reason
- Override audit trail
- Feedback loop for improving rule accuracy

### 24.3 Quality Assurance

- Monthly review of a random sample of completed sessions
- Analysis of red-flag trigger rates (unexpected increases or decreases flagged)
- Analysis of OTC recommendation patterns
- User feedback collection and analysis
- Adverse event reporting mechanism

---

## Appendix A: Glossary

| Term | Definition |
|---|---|
| Disposition | The triage outcome level assigned to a session |
| Red flag | A symptom or symptom combination indicating possible serious or life-threatening condition |
| Gating | The process of checking whether a recommendation is safe to provide given patient context |
| OTC | Over-the-counter (medications available without prescription) |
| SaMD | Software as a Medical Device |
| DPIA | Data Protection Impact Assessment |
| PHI | Protected Health Information |
| Escalation | Raising the urgency level of a triage session |
| Safety net | Advice given to a patient about when to return for reassessment |

---

## Appendix B: Document Revision History

| Version | Date | Author | Changes |
|---|---|---|---|
| 0.1.0 | 2026-03-14 | System | Initial draft — MVP |

---

*This document is a living reference. It should be updated with each significant product change and reviewed at least quarterly by the clinical governance team.*
