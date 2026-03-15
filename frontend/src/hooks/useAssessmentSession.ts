import { useSessionStore } from "@/stores/sessionStore";
import { useUIStore } from "@/stores/uiStore";
import { api } from "@/services/api";
import type { FollowUpAnswer } from "@/types";

export function useAssessmentSession() {
  const store = useSessionStore();
  const { setStep } = useUIStore();

  const startSession = async () => {
    store.setLoading(true);
    store.setError(null);
    try {
      const res = await api.startSession({
        patient_profile: store.patientProfile,
        symptoms: store.symptoms,
      });
      store.setSessionResponse(res);
      if (res.status === "escalated") {
        setStep("results");
      } else {
        setStep("assessment");
      }
    } catch (e: any) {
      store.setError(e.message);
    } finally {
      store.setLoading(false);
    }
  };

  const submitAnswers = async (answers: FollowUpAnswer[]) => {
    if (!store.sessionId) return;
    store.setLoading(true);
    store.setError(null);
    try {
      answers.forEach((a) => store.addAnswer(a));
      const res = await api.submitAnswers({
        session_id: store.sessionId,
        answers,
      });
      store.setSessionResponse(res);
      if (res.status === "completed" || res.status === "escalated" || res.assessment) {
        setStep("results");
      }
    } catch (e: any) {
      store.setError(e.message);
    } finally {
      store.setLoading(false);
    }
  };

  const resetAll = () => {
    store.reset();
    useUIStore.getState().reset();
  };

  return { startSession, submitAnswers, resetAll };
}
