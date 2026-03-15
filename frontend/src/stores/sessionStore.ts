import { create } from "zustand";
import type {
  PatientProfile,
  SymptomEntry,
  FollowUpQuestion,
  FollowUpAnswer,
  AssessmentResult,
  RedFlagResult,
  ConsultationSummary,
  AgeBracket,
  SexAtBirth,
} from "@/types";

export interface SessionState {
  sessionId: string | null;
  status: string;
  patientProfile: PatientProfile;
  symptoms: SymptomEntry[];
  followUpQuestions: FollowUpQuestion[];
  followUpAnswers: FollowUpAnswer[];
  redFlags: RedFlagResult[];
  escalation: { level: string; message: string } | null;
  assessment: AssessmentResult | null;
  summary: ConsultationSummary | null;
  loading: boolean;
  error: string | null;

  setPatientProfile: (p: Partial<PatientProfile>) => void;
  addSymptom: (s: SymptomEntry) => void;
  removeSymptom: (code: string) => void;
  setSymptoms: (s: SymptomEntry[]) => void;
  setSessionResponse: (data: {
    session_id?: string;
    status?: string;
    red_flags?: RedFlagResult[];
    escalation?: { level: string; message: string } | null;
    follow_up_questions?: FollowUpQuestion[];
    assessment?: AssessmentResult | null;
  }) => void;
  addAnswer: (a: FollowUpAnswer) => void;
  setAnswers: (a: FollowUpAnswer[]) => void;
  setSummary: (s: ConsultationSummary) => void;
  setLoading: (v: boolean) => void;
  setError: (e: string | null) => void;
  reset: () => void;
}

const DEFAULT_PROFILE: PatientProfile = {
  age_bracket: "adult_18_39" as AgeBracket,
  age_years: null,
  sex_at_birth: "prefer_not_to_say" as SexAtBirth,
  is_pregnant: null,
  is_breastfeeding: null,
  known_allergies: [],
  chronic_conditions: [],
  current_medications: [],
  temperature_celsius: null,
  pain_score: null,
  is_immunocompromised: false,
  recent_travel: null,
  failed_otc_treatment: [],
};

export const useSessionStore = create<SessionState>((set) => ({
  sessionId: null,
  status: "intake",
  patientProfile: { ...DEFAULT_PROFILE },
  symptoms: [],
  followUpQuestions: [],
  followUpAnswers: [],
  redFlags: [],
  escalation: null,
  assessment: null,
  summary: null,
  loading: false,
  error: null,

  setPatientProfile: (p) =>
    set((s) => ({ patientProfile: { ...s.patientProfile, ...p } })),

  addSymptom: (sym) =>
    set((s) => ({
      symptoms: s.symptoms.some((x) => x.symptom_code === sym.symptom_code)
        ? s.symptoms
        : [...s.symptoms, sym],
    })),

  removeSymptom: (code) =>
    set((s) => ({
      symptoms: s.symptoms.filter((x) => x.symptom_code !== code),
    })),

  setSymptoms: (symptoms) => set({ symptoms }),

  setSessionResponse: (data) =>
    set((s) => ({
      sessionId: data.session_id ?? s.sessionId,
      status: data.status ?? s.status,
      redFlags: data.red_flags ?? s.redFlags,
      escalation: data.escalation ?? s.escalation,
      followUpQuestions: data.follow_up_questions ?? s.followUpQuestions,
      assessment: data.assessment ?? s.assessment,
    })),

  addAnswer: (a) =>
    set((s) => ({ followUpAnswers: [...s.followUpAnswers, a] })),

  setAnswers: (answers) => set({ followUpAnswers: answers }),

  setSummary: (summary) => set({ summary }),

  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),

  reset: () =>
    set({
      sessionId: null,
      status: "intake",
      patientProfile: { ...DEFAULT_PROFILE },
      symptoms: [],
      followUpQuestions: [],
      followUpAnswers: [],
      redFlags: [],
      escalation: null,
      assessment: null,
      summary: null,
      loading: false,
      error: null,
    }),
}));
