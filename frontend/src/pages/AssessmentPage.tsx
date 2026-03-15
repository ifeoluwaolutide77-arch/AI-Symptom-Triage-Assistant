import React, { useState, useEffect } from "react";
import { ArrowRight, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { ProgressStepper } from "@/components/ui/ProgressStepper";
import { Alert } from "@/components/ui/Alert";
import { FollowUpQuestionCard } from "@/components/assessment/FollowUpQuestionCard";
import { RedFlagBanner } from "@/components/assessment/RedFlagBanner";
import { useSessionStore } from "@/stores/sessionStore";
import { useUIStore } from "@/stores/uiStore";
import { api } from "@/services/api";
import type { FollowUpAnswer } from "@/types";

export function AssessmentPage() {
  const {
    sessionId,
    followUpQuestions,
    redFlags,
    escalation,
    loading,
    error,
    setLoading,
    setError,
    setSessionResponse,
    addAnswer,
  } = useSessionStore();
  const setStep = useUIStore((s) => s.setStep);

  const [localAnswers, setLocalAnswers] = useState<Record<string, string | string[]>>({});

  useEffect(() => {
    setLocalAnswers({});
  }, [followUpQuestions]);

  const handleAnswer = (questionId: string, value: string | string[]) => {
    setLocalAnswers((prev) => ({ ...prev, [questionId]: value }));
  };

  const answeredCount = Object.keys(localAnswers).length;
  const requiredCount = followUpQuestions.filter((q) => q.is_safety_critical).length;
  const safetyCriticalAnswered = followUpQuestions
    .filter((q) => q.is_safety_critical)
    .every((q) => localAnswers[q.question_id] !== undefined);

  const canSubmit = answeredCount > 0 && safetyCriticalAnswered;

  const handleSubmit = async () => {
    if (!sessionId || !canSubmit) return;
    setLoading(true);
    setError(null);
    try {
      const answers: FollowUpAnswer[] = Object.entries(localAnswers).map(
        ([qid, val]) => ({
          question_id: qid,
          answer_value: val,
        })
      );
      answers.forEach((a) => addAnswer(a));

      const res = await api.submitAnswers({
        session_id: sessionId,
        answers,
      });
      setSessionResponse(res);

      if (
        res.status === "completed" ||
        res.status === "escalated" ||
        res.assessment
      ) {
        setStep("results");
      }
    } catch (e: any) {
      setError(e.message || "Failed to submit answers");
    } finally {
      setLoading(false);
    }
  };

  const handleSkip = async () => {
    if (!sessionId) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.completeSession(sessionId);
      setSessionResponse(res);
      setStep("results");
    } catch (e: any) {
      setError(e.message || "Failed to complete session");
    } finally {
      setLoading(false);
    }
  };

  if (followUpQuestions.length === 0 && !loading) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-8 text-center">
        <Loader2 className="h-8 w-8 animate-spin text-clinical-500 mx-auto mb-4" />
        <p className="text-gray-500">Preparing assessment questions...</p>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <ProgressStepper current="assessment" />

      <div className="mt-8 space-y-4">
        <RedFlagBanner redFlags={redFlags} escalation={escalation} />

        <Card>
          <h3 className="text-base font-semibold text-gray-800 mb-1">
            Follow-Up Questions
          </h3>
          <p className="text-sm text-gray-500 mb-4">
            Please answer these questions to help us better understand your
            symptoms. Questions marked with a warning icon are particularly
            important for safety.
          </p>
          <div className="space-y-3">
            {followUpQuestions.map((q) => (
              <FollowUpQuestionCard
                key={q.question_id}
                question={q}
                onAnswer={(val) => handleAnswer(q.question_id, val)}
                currentAnswer={localAnswers[q.question_id]}
              />
            ))}
          </div>
        </Card>

        {error && (
          <Alert variant="error" title="Error">
            {error}
          </Alert>
        )}

        <div className="flex items-center justify-between">
          <Button variant="ghost" size="sm" onClick={handleSkip} disabled={loading}>
            Skip remaining questions
          </Button>
          <Button
            size="lg"
            disabled={!canSubmit}
            loading={loading}
            onClick={handleSubmit}
          >
            Submit Answers
            <ArrowRight className="h-5 w-5 ml-2" />
          </Button>
        </div>
      </div>
    </div>
  );
}
