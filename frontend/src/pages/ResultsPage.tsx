import React from "react";
import { FileText, ArrowRight, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";
import { ProgressStepper } from "@/components/ui/ProgressStepper";
import { DispositionBanner } from "@/components/results/DispositionBanner";
import { ConditionCard } from "@/components/results/ConditionCard";
import { OTCSuggestionCard } from "@/components/results/OTCSuggestionCard";
import { RedFlagBanner } from "@/components/assessment/RedFlagBanner";
import { useSessionStore } from "@/stores/sessionStore";
import { useUIStore } from "@/stores/uiStore";

export function ResultsPage() {
  const { assessment, redFlags, escalation, reset: resetSession } = useSessionStore();
  const { setStep, reset: resetUI } = useUIStore();

  if (!assessment) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-8 text-center">
        <p className="text-gray-500">No assessment data available.</p>
        <Button
          variant="secondary"
          className="mt-4"
          onClick={() => {
            resetSession();
            resetUI();
          }}
        >
          <RotateCcw className="h-4 w-4 mr-1.5" />
          Start Over
        </Button>
      </div>
    );
  }

  const { disposition, possible_conditions, otc_suggestions, ai_explanation, disclaimer } =
    assessment;

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <ProgressStepper current="results" />

      <div className="mt-8 space-y-6">
        <DispositionBanner disposition={disposition} />

        {redFlags.length > 0 && (
          <RedFlagBanner redFlags={redFlags} escalation={escalation} />
        )}

        {ai_explanation && (
          <Card>
            <h3 className="text-base font-semibold text-gray-800 mb-2">
              Assessment Overview
            </h3>
            <p className="text-sm text-gray-600 whitespace-pre-line">
              {ai_explanation}
            </p>
          </Card>
        )}

        {possible_conditions.length > 0 && (
          <div>
            <h3 className="text-base font-semibold text-gray-800 mb-3">
              Possible Conditions to Consider
            </h3>
            <p className="text-xs text-gray-500 mb-3">
              These are possible explanations based on your reported symptoms —
              not confirmed diagnoses. Discuss with a healthcare professional.
            </p>
            <div className="space-y-3">
              {possible_conditions.map((c) => (
                <ConditionCard key={c.condition_id} condition={c} />
              ))}
            </div>
          </div>
        )}

        {otc_suggestions.length > 0 && (
          <div>
            <h3 className="text-base font-semibold text-gray-800 mb-3">
              OTC & Self-Care Suggestions
            </h3>
            <p className="text-xs text-gray-500 mb-3">
              The following may help relieve your symptoms. Always check with a
              pharmacist and follow product labels.
            </p>
            <div className="space-y-3">
              {otc_suggestions.map((s: any) => (
                <OTCSuggestionCard key={s.id} suggestion={s} />
              ))}
            </div>
          </div>
        )}

        <Alert variant="info" title="Important Disclaimer">
          {disclaimer}
        </Alert>

        <div className="flex items-center justify-between">
          <Button
            variant="ghost"
            onClick={() => {
              resetSession();
              resetUI();
            }}
          >
            <RotateCcw className="h-4 w-4 mr-1.5" />
            Start New Assessment
          </Button>
          <Button size="lg" onClick={() => setStep("summary")}>
            <FileText className="h-5 w-5 mr-2" />
            View Consultation Summary
            <ArrowRight className="h-5 w-5 ml-2" />
          </Button>
        </div>
      </div>
    </div>
  );
}
