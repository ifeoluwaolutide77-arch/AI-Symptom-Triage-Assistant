import React from "react";
import { Check } from "lucide-react";
import type { AppStep } from "@/stores/uiStore";

const STEPS: { key: AppStep; label: string }[] = [
  { key: "intake", label: "Symptoms" },
  { key: "assessment", label: "Assessment" },
  { key: "results", label: "Results" },
  { key: "summary", label: "Summary" },
];

const stepIndex = (step: AppStep) => STEPS.findIndex((s) => s.key === step);

export function ProgressStepper({ current }: { current: AppStep }) {
  const currentIdx = stepIndex(current);

  return (
    <nav aria-label="Progress" className="w-full no-print">
      <ol className="flex items-center justify-between">
        {STEPS.map((step, idx) => {
          const isComplete = idx < currentIdx;
          const isCurrent = idx === currentIdx;
          return (
            <li key={step.key} className="flex items-center flex-1">
              <div className="flex flex-col items-center w-full">
                <div
                  className={`flex items-center justify-center w-8 h-8 rounded-full border-2 text-sm font-semibold transition-colors ${
                    isComplete
                      ? "bg-clinical-600 border-clinical-600 text-white"
                      : isCurrent
                      ? "border-clinical-600 text-clinical-600 bg-clinical-50"
                      : "border-gray-300 text-gray-400 bg-white"
                  }`}
                >
                  {isComplete ? <Check className="h-4 w-4" /> : idx + 1}
                </div>
                <span
                  className={`mt-1 text-xs ${
                    isCurrent
                      ? "text-clinical-700 font-medium"
                      : isComplete
                      ? "text-clinical-600"
                      : "text-gray-400"
                  }`}
                >
                  {step.label}
                </span>
              </div>
              {idx < STEPS.length - 1 && (
                <div
                  className={`flex-1 h-0.5 mx-2 mt-[-16px] ${
                    idx < currentIdx ? "bg-clinical-600" : "bg-gray-200"
                  }`}
                />
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
