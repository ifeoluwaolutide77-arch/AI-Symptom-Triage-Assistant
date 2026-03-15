import React, { useEffect, useState } from "react";
import { Loader2, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";
import { ProgressStepper } from "@/components/ui/ProgressStepper";
import { ExportControls } from "@/components/summary/ExportControls";
import { useSessionStore } from "@/stores/sessionStore";
import { useUIStore } from "@/stores/uiStore";
import { api } from "@/services/api";
import { exportToPdf } from "@/utils/exportPdf";
import { summaryToText, copyTextToClipboard } from "@/utils/exportText";
import type { ConsultationSummary } from "@/types";

export function SummaryPage() {
  const { sessionId, setSummary, summary, reset: resetSession } = useSessionStore();
  const { reset: resetUI } = useUIStore();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!sessionId) return;
    setLoading(true);
    api
      .getSummary(sessionId)
      .then((data) => setSummary(data as ConsultationSummary))
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [sessionId, setSummary]);

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-8 text-center">
        <Loader2 className="h-8 w-8 animate-spin text-clinical-500 mx-auto mb-4" />
        <p className="text-gray-500">Generating consultation summary...</p>
      </div>
    );
  }

  if (error || !summary) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-8">
        <Alert variant="error" title="Error">{error || "No summary available"}</Alert>
      </div>
    );
  }

  const ctx = summary.patient_context as Record<string, any>;
  const disp = summary.triage_disposition as Record<string, any>;

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <ProgressStepper current="summary" />

      <div className="mt-6 mb-4">
        <ExportControls
          onPrint={() => window.print()}
          onDownloadPdf={() => exportToPdf("summary-content")}
          onCopyText={async () => {
            const text = summaryToText(summary);
            await copyTextToClipboard(text);
          }}
          onExportJson={() => {
            const blob = new Blob([JSON.stringify(summary, null, 2)], {
              type: "application/json",
            });
            const url = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = url;
            a.download = `triage-summary-${summary.session_id}.json`;
            a.click();
            URL.revokeObjectURL(url);
          }}
        />
      </div>

      <div id="summary-content" className="space-y-5">
        <Card>
          <div className="text-center mb-4 pb-4 border-b border-gray-100">
            <h2 className="text-xl font-bold text-gray-900">
              Consultation Summary
            </h2>
            <p className="text-sm text-gray-500">
              AI Symptom Triage Assistant | Session: {summary.session_id}
            </p>
            <p className="text-xs text-gray-400">
              Generated: {new Date(summary.generated_at).toLocaleString()}
            </p>
          </div>

          <div className="space-y-4">
            <section>
              <h4 className="text-sm font-semibold text-gray-800 mb-2">
                Patient Context
              </h4>
              <div className="text-sm text-gray-600 grid grid-cols-2 gap-1">
                {ctx.age_bracket && <p>Age group: {String(ctx.age_bracket).replace(/_/g, " ")}</p>}
                {ctx.sex_at_birth && <p>Sex: {String(ctx.sex_at_birth)}</p>}
                {ctx.is_pregnant && <p className="text-caution-700 font-medium">Pregnant</p>}
                {ctx.is_immunocompromised && (
                  <p className="text-caution-700 font-medium">Immunocompromised</p>
                )}
                {ctx.temperature_celsius && <p>Temperature: {ctx.temperature_celsius}°C</p>}
              </div>
              {Array.isArray(ctx.known_allergies) && ctx.known_allergies.length > 0 && (
                <p className="text-sm text-gray-600 mt-1">
                  Allergies: {ctx.known_allergies.join(", ")}
                </p>
              )}
              {Array.isArray(ctx.current_medications) && ctx.current_medications.length > 0 && (
                <p className="text-sm text-gray-600 mt-1">
                  Medications: {ctx.current_medications.join(", ")}
                </p>
              )}
            </section>

            <section>
              <h4 className="text-sm font-semibold text-gray-800 mb-2">
                Presenting Symptoms
              </h4>
              <ul className="text-sm text-gray-600 space-y-0.5">
                {summary.presenting_symptoms.map((s: any, i: number) => (
                  <li key={i}>• {s.description || s.symptom_code}</li>
                ))}
              </ul>
            </section>

            {summary.follow_up_responses.length > 0 && (
              <section>
                <h4 className="text-sm font-semibold text-gray-800 mb-2">
                  Follow-Up Responses
                </h4>
                <div className="text-sm text-gray-600 space-y-1">
                  {summary.follow_up_responses.map((r: any, i: number) => (
                    <p key={i}>
                      <span className="font-medium">{r.question_id}:</span>{" "}
                      {Array.isArray(r.answer) ? r.answer.join(", ") : r.answer}
                    </p>
                  ))}
                </div>
              </section>
            )}

            <section className={`p-4 rounded-lg ${
              disp.level === "emergency_now" ? "bg-danger-50" :
              disp.level === "urgent_same_day" ? "bg-caution-50" :
              "bg-clinical-50"
            }`}>
              <h4 className="text-sm font-semibold text-gray-800 mb-1">
                Triage Disposition
              </h4>
              <p className="text-sm font-bold text-gray-900">{disp.headline}</p>
              <p className="text-sm text-gray-600">{disp.explanation}</p>
            </section>

            {!summary.red_flags_absent && summary.red_flags_identified.length > 0 && (
              <section className="bg-danger-50 p-4 rounded-lg">
                <h4 className="text-sm font-semibold text-danger-800 mb-2">
                  Red Flags Identified
                </h4>
                {summary.red_flags_identified.map((rf: any, i: number) => (
                  <div key={i} className="text-sm text-gray-700 mb-2 last:mb-0">
                    <p className="font-medium">[{rf.severity}] {rf.name}</p>
                    <p>{rf.message}</p>
                    <p className="text-xs">Action: {rf.action}</p>
                  </div>
                ))}
              </section>
            )}

            {summary.possible_conditions.length > 0 && (
              <section>
                <h4 className="text-sm font-semibold text-gray-800 mb-2">
                  Possible Conditions Considered
                </h4>
                {summary.possible_conditions.map((c: any, i: number) => (
                  <div key={i} className="text-sm text-gray-600 mb-1.5">
                    <p>
                      <span className="font-medium">{c.name}</span>{" "}
                      <span className="text-xs text-gray-500">({c.likelihood})</span>
                    </p>
                    <p className="text-xs">{c.reasoning}</p>
                  </div>
                ))}
              </section>
            )}

            {summary.otc_suggestions.length > 0 && (
              <section>
                <h4 className="text-sm font-semibold text-gray-800 mb-2">
                  OTC & Self-Care Suggestions
                </h4>
                {summary.otc_suggestions.map((s: any, i: number) => (
                  <p key={i} className="text-sm text-gray-600">
                    • {s.category_label}: {s.purpose}
                  </p>
                ))}
              </section>
            )}

            {summary.safety_net_advice.length > 0 && (
              <section>
                <h4 className="text-sm font-semibold text-gray-800 mb-2">
                  Safety-Net Advice
                </h4>
                <ul className="text-sm text-gray-600 space-y-0.5">
                  {summary.safety_net_advice.map((a, i) => (
                    <li key={i}>• {a}</li>
                  ))}
                </ul>
              </section>
            )}

            <section className="bg-gray-50 p-4 rounded-lg border border-gray-200">
              <h4 className="text-xs font-semibold text-gray-700 mb-1 uppercase">
                Disclaimer
              </h4>
              <p className="text-xs text-gray-500">{summary.disclaimer}</p>
            </section>
          </div>
        </Card>
      </div>

      <div className="mt-6 flex justify-center no-print">
        <Button
          variant="secondary"
          onClick={() => {
            resetSession();
            resetUI();
          }}
        >
          <RotateCcw className="h-4 w-4 mr-1.5" />
          Start New Assessment
        </Button>
      </div>
    </div>
  );
}
