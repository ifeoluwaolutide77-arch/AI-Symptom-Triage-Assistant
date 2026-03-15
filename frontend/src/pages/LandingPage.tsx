import React from "react";
import { Shield, ClipboardList, FileText, ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { useUIStore } from "@/stores/uiStore";

export function LandingPage() {
  const setStep = useUIStore((s) => s.setStep);

  return (
    <div className="min-h-screen flex flex-col">
      <div className="flex-1 flex flex-col items-center justify-center px-4 py-12">
        <div className="text-center max-w-2xl mx-auto mb-12">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-clinical-100 mb-6">
            <Shield className="h-8 w-8 text-clinical-600" />
          </div>
          <h1 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
            AI Symptom Triage Assistant
          </h1>
          <p className="text-lg text-gray-600 mb-2">
            Structured symptom assessment and care navigation support
          </p>
          <p className="text-sm text-gray-500">
            For clinics, pharmacies, and telehealth pre-assessment workflows
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 max-w-3xl mx-auto mb-12">
          <div className="bg-white rounded-xl border border-gray-200 p-5 text-center shadow-sm">
            <ClipboardList className="h-8 w-8 text-clinical-500 mx-auto mb-3" />
            <h3 className="font-semibold text-gray-900 mb-1">Structured Assessment</h3>
            <p className="text-sm text-gray-500">
              Guided symptom collection with clinically relevant follow-up questions
            </p>
          </div>
          <div className="bg-white rounded-xl border border-gray-200 p-5 text-center shadow-sm">
            <Shield className="h-8 w-8 text-safe-500 mx-auto mb-3" />
            <h3 className="font-semibold text-gray-900 mb-1">Safety-First Triage</h3>
            <p className="text-sm text-gray-500">
              Red-flag detection with clear escalation and referral guidance
            </p>
          </div>
          <div className="bg-white rounded-xl border border-gray-200 p-5 text-center shadow-sm">
            <FileText className="h-8 w-8 text-clinical-500 mx-auto mb-3" />
            <h3 className="font-semibold text-gray-900 mb-1">Exportable Summary</h3>
            <p className="text-sm text-gray-500">
              Generate printable consultation summaries for clinical records
            </p>
          </div>
        </div>

        <Button size="lg" onClick={() => setStep("disclaimer")}>
          Begin Assessment
          <ArrowRight className="h-5 w-5 ml-2" />
        </Button>

        <p className="mt-8 text-xs text-gray-400 max-w-md text-center">
          This tool does not provide medical diagnoses. It is designed to
          support — not replace — professional clinical judgement.
        </p>
      </div>
    </div>
  );
}
