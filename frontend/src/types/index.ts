/* =========================================================
   TypeScript type definitions mirroring the backend Pydantic
   schemas. Keep in sync with backend/app/schemas/*.py
   ========================================================= */

// ---- Enums ----

export type AgeBracket =
  | "infant_0_1"
  | "toddler_1_3"
  | "child_4_11"
  | "adolescent_12_17"
  | "adult_18_39"
  | "adult_40_64"
  | "elderly_65_plus";

export type SexAtBirth = "male" | "female" | "intersex" | "prefer_not_to_say";

export type SessionStatus =
  | "intake"
  | "follow_up"
  | "assessing"
  | "completed"
  | "escalated";

export type FollowUpQuestionType =
  | "single_choice"
  | "multi_choice"
  | "yes_no"
  | "numeric"
  | "free_text";

export type DispositionLevel =
  | "emergency_now"
  | "urgent_same_day"
  | "clinician_review_soon"
  | "pharmacist_guided_self_care"
  | "self_care_with_watchful_waiting";

export type ConditionLikelihood =
  | "high"
  | "moderate"
  | "low_but_serious"
  | "possible";

export type OTCCategory =
  | "analgesic_antipyretic"
  | "oral_rehydration"
  | "nasal_saline"
  | "cough_suppressant"
  | "expectorant"
  | "decongestant"
  | "throat_soothing"
  | "antacid"
  | "anti_diarrheal"
  | "antihistamine"
  | "topical_skin"
  | "eye_comfort"
  | "menstrual_pain"
  | "constipation_support"
  | "supportive_non_drug";

// ---- Patient / Symptom ----

export interface SymptomEntry {
  symptom_code: string;
  description?: string;
  duration_hours?: number | null;
  severity?: number | null;
  onset?: string | null;
  frequency?: string | null;
  progression?: string | null;
  body_location?: string | null;
}

export interface PatientProfile {
  age_bracket: AgeBracket;
  age_years?: number | null;
  sex_at_birth: SexAtBirth;
  is_pregnant?: boolean | null;
  is_breastfeeding?: boolean | null;
  known_allergies: string[];
  chronic_conditions: string[];
  current_medications: string[];
  temperature_celsius?: number | null;
  pain_score?: number | null;
  is_immunocompromised: boolean;
  recent_travel?: boolean | null;
  failed_otc_treatment: string[];
}

// ---- Session / Follow-Up ----

export interface FollowUpQuestion {
  question_id: string;
  question_text: string;
  question_type: FollowUpQuestionType;
  options?: string[] | null;
  domain: string;
  is_safety_critical: boolean;
  help_text?: string | null;
}

export interface FollowUpAnswer {
  question_id: string;
  answer_value: string | string[];
  answered_at?: string;
}

// ---- Assessment ----

export interface RedFlagResult {
  rule_id: string;
  rule_name: string;
  severity: DispositionLevel;
  user_message: string;
  clinical_rationale: string;
  recommended_action: string;
  matched_symptoms: string[];
  matched_conditions: Record<string, unknown>;
}

export interface PossibleCondition {
  condition_id: string;
  name: string;
  likelihood: ConditionLikelihood;
  reasoning: string;
  matching_symptoms: string[];
  domain: string;
  is_serious: boolean;
  seek_care_note: string;
}

export interface TriageDisposition {
  level: DispositionLevel;
  headline: string;
  explanation: string;
  safety_net_advice: string[];
  red_flags_found: RedFlagResult[];
}

export interface AssessmentResult {
  session_id: string;
  disposition: TriageDisposition;
  possible_conditions: PossibleCondition[];
  red_flag_results: RedFlagResult[];
  otc_suggestions: OTCRecommendation[];
  ai_explanation: string;
  disclaimer: string;
}

// ---- OTC ----

export interface OTCRecommendation {
  id: string;
  symptom_target: string;
  medication_category: OTCCategory;
  category_label: string;
  examples: string[];
  purpose: string;
  major_cautions: string[];
  contraindicated_for: string[];
  age_restriction?: string | null;
  pregnancy_safe: boolean;
  breastfeeding_safe: boolean;
  seek_care_triggers: string[];
  label_note: string;
  non_drug_advice: string[];
}

// ---- Summary ----

export interface ConsultationSummary {
  session_id: string;
  generated_at: string;
  patient_context: Record<string, unknown>;
  presenting_symptoms: Record<string, unknown>[];
  follow_up_responses: Record<string, unknown>[];
  assessment_overview: string;
  possible_conditions: Record<string, unknown>[];
  red_flags_identified: Record<string, unknown>[];
  red_flags_absent: boolean;
  triage_disposition: Record<string, unknown>;
  otc_suggestions: Record<string, unknown>[];
  supportive_care: string[];
  safety_net_advice: string[];
  ai_explanation: string;
  disclaimer: string;
}

// ---- API Request / Response ----

export interface StartSessionRequest {
  patient_profile: PatientProfile;
  symptoms: SymptomEntry[];
}

export interface StartSessionResponse {
  session_id: string;
  status: SessionStatus;
  red_flags: RedFlagResult[];
  escalation: { level: DispositionLevel; message: string } | null;
  follow_up_questions: FollowUpQuestion[];
  message: string;
}

export interface AnswerRequest {
  session_id: string;
  answers: FollowUpAnswer[];
}

export interface AnswerResponse {
  session_id: string;
  status: SessionStatus;
  red_flags: RedFlagResult[];
  escalation: { level: DispositionLevel; message: string } | null;
  follow_up_questions: FollowUpQuestion[];
  assessment: AssessmentResult | null;
  message: string;
}

// ---- Symptom catalog for intake UI ----

export interface SymptomOption {
  code: string;
  label: string;
  domain: string;
  common: boolean;
}

export const SYMPTOM_CATALOG: SymptomOption[] = [
  { code: "headache", label: "Headache", domain: "headache", common: true },
  { code: "fever", label: "Fever / elevated temperature", domain: "fever", common: true },
  { code: "cough", label: "Cough", domain: "cough", common: true },
  { code: "sore_throat", label: "Sore throat", domain: "sore_throat", common: true },
  { code: "runny_nose", label: "Runny or stuffy nose", domain: "upper_respiratory", common: true },
  { code: "sneezing", label: "Sneezing", domain: "upper_respiratory", common: true },
  { code: "body_aches", label: "Body aches / muscle pain", domain: "musculoskeletal", common: true },
  { code: "fatigue", label: "Fatigue / tiredness", domain: "general", common: true },
  { code: "nausea", label: "Nausea", domain: "gi", common: true },
  { code: "vomiting", label: "Vomiting", domain: "gi", common: true },
  { code: "diarrhea", label: "Diarrhoea", domain: "gi", common: true },
  { code: "abdominal_pain", label: "Abdominal / stomach pain", domain: "gi", common: true },
  { code: "chest_pain", label: "Chest pain", domain: "chest", common: false },
  { code: "shortness_of_breath", label: "Shortness of breath", domain: "chest", common: false },
  { code: "dizziness", label: "Dizziness / lightheadedness", domain: "general", common: true },
  { code: "rash", label: "Skin rash or irritation", domain: "skin", common: true },
  { code: "itching", label: "Itching", domain: "skin", common: true },
  { code: "eye_redness", label: "Eye redness or irritation", domain: "eye", common: false },
  { code: "eye_discharge", label: "Eye discharge", domain: "eye", common: false },
  { code: "urinary_frequency", label: "Frequent urination", domain: "urinary", common: false },
  { code: "urinary_burning", label: "Burning during urination", domain: "urinary", common: false },
  { code: "back_pain", label: "Back pain", domain: "musculoskeletal", common: true },
  { code: "joint_pain", label: "Joint pain", domain: "musculoskeletal", common: true },
  { code: "neck_stiffness", label: "Neck stiffness", domain: "general", common: false },
  { code: "confusion", label: "Confusion / disorientation", domain: "neurological", common: false },
  { code: "fainting", label: "Fainting or near-fainting", domain: "neurological", common: false },
  { code: "seizure", label: "Seizure", domain: "neurological", common: false },
  { code: "allergic_reaction", label: "Allergic reaction signs", domain: "allergy", common: false },
  { code: "swelling_face", label: "Swelling of face / lips / tongue", domain: "allergy", common: false },
  { code: "hives", label: "Hives", domain: "allergy", common: false },
  { code: "heartburn", label: "Heartburn / acid reflux", domain: "gi", common: true },
  { code: "constipation", label: "Constipation", domain: "gi", common: true },
  { code: "menstrual_pain", label: "Menstrual pain / cramps", domain: "menstrual", common: false },
  { code: "heavy_bleeding_menstrual", label: "Unusually heavy menstrual bleeding", domain: "menstrual", common: false },
  { code: "vaginal_bleeding_unexpected", label: "Unexpected vaginal bleeding", domain: "menstrual", common: false },
  { code: "bloody_stool", label: "Blood in stool", domain: "gi", common: false },
  { code: "bloody_vomit", label: "Blood in vomit", domain: "gi", common: false },
  { code: "difficulty_swallowing", label: "Difficulty swallowing", domain: "sore_throat", common: false },
  { code: "ear_pain", label: "Ear pain", domain: "upper_respiratory", common: true },
  { code: "wheezing", label: "Wheezing", domain: "cough", common: false },
];
