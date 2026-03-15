import React from "react";
import { useUIStore } from "@/stores/uiStore";
import { LandingPage } from "@/pages/LandingPage";
import { DisclaimerPage } from "@/pages/DisclaimerPage";
import { IntakePage } from "@/pages/IntakePage";
import { AssessmentPage } from "@/pages/AssessmentPage";
import { ResultsPage } from "@/pages/ResultsPage";
import { SummaryPage } from "@/pages/SummaryPage";

export default function App() {
  const currentStep = useUIStore((s) => s.currentStep);

  const renderPage = () => {
    switch (currentStep) {
      case "landing":
        return <LandingPage />;
      case "disclaimer":
        return <DisclaimerPage />;
      case "intake":
        return <IntakePage />;
      case "assessment":
        return <AssessmentPage />;
      case "results":
        return <ResultsPage />;
      case "summary":
        return <SummaryPage />;
      default:
        return <LandingPage />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 no-print">
        <div className="max-w-5xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-clinical-600 rounded-lg flex items-center justify-center">
              <svg
                className="w-5 h-5 text-white"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"
                />
              </svg>
            </div>
            <span className="font-semibold text-gray-900 text-sm">
              Symptom Triage Assistant
            </span>
          </div>
          <span className="text-xs text-gray-400">
            Triage Support Tool — Not a Diagnostic Service
          </span>
        </div>
      </header>
      <main>{renderPage()}</main>
    </div>
  );
}
