import React, { useState } from "react";
import { AlertTriangle, ArrowLeft } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { useUIStore } from "@/stores/uiStore";

export function DisclaimerPage() {
  const { acceptDisclaimer, setStep } = useUIStore();
  const [accepted, setAccepted] = useState(false);

  return (
    <div className="min-h-screen flex items-center justify-center px-4 py-12">
      <div className="max-w-2xl w-full">
        <div className="bg-white rounded-2xl border border-gray-200 shadow-sm p-8">
          <div className="flex items-center gap-3 mb-6">
            <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-caution-50">
              <AlertTriangle className="h-5 w-5 text-caution-500" />
            </div>
            <h2 className="text-xl font-bold text-gray-900">
              Important Information Before You Begin
            </h2>
          </div>

          <div className="space-y-4 mb-6">
            <div>
              <h3 className="text-sm font-semibold text-gray-800 mb-2">
                This tool IS:
              </h3>
              <ul className="text-sm text-gray-600 space-y-1.5">
                <li className="flex items-start gap-2">
                  <span className="text-safe-500 mt-0.5">✓</span>
                  A structured symptom triage support tool
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-safe-500 mt-0.5">✓</span>
                  Designed to help organise symptoms and guide next steps
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-safe-500 mt-0.5">✓</span>
                  Intended to support conversations with healthcare professionals
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-safe-500 mt-0.5">✓</span>
                  Able to detect potential red-flag symptoms requiring urgent attention
                </li>
              </ul>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-gray-800 mb-2">
                This tool is NOT:
              </h3>
              <ul className="text-sm text-gray-600 space-y-1.5">
                <li className="flex items-start gap-2">
                  <span className="text-danger-500 mt-0.5">✗</span>
                  A replacement for professional medical advice, diagnosis, or treatment
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-danger-500 mt-0.5">✗</span>
                  Able to provide definitive diagnoses
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-danger-500 mt-0.5">✗</span>
                  A substitute for calling emergency services when you feel seriously unwell
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-danger-500 mt-0.5">✗</span>
                  Able to prescribe medication
                </li>
              </ul>
            </div>

            <div className="bg-danger-50 border border-danger-200 rounded-lg p-3">
              <p className="text-sm text-danger-800 font-medium">
                If you are experiencing a medical emergency — such as chest pain,
                difficulty breathing, severe bleeding, loss of consciousness, or
                stroke symptoms — call your local emergency number immediately.
                Do not use this tool in an emergency.
              </p>
            </div>
          </div>

          <label className="flex items-start gap-3 mb-6 cursor-pointer">
            <input
              type="checkbox"
              checked={accepted}
              onChange={(e) => setAccepted(e.target.checked)}
              className="mt-0.5 h-4 w-4 text-clinical-600 border-gray-300 rounded focus:ring-clinical-400"
            />
            <span className="text-sm text-gray-700">
              I understand that this tool is for informational and triage-support
              purposes only and does not replace professional medical care. I will
              seek appropriate medical attention as advised.
            </span>
          </label>

          <div className="flex items-center justify-between">
            <Button variant="ghost" onClick={() => setStep("landing")}>
              <ArrowLeft className="h-4 w-4 mr-1.5" />
              Go Back
            </Button>
            <Button disabled={!accepted} onClick={acceptDisclaimer}>
              Continue to Assessment
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
