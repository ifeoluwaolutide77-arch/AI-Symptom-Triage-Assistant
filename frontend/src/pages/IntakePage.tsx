import React from "react";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { ProgressStepper } from "@/components/ui/ProgressStepper";
import { Alert } from "@/components/ui/Alert";
import { SymptomSelector } from "@/components/intake/SymptomSelector";
import { PatientContextForm } from "@/components/intake/PatientContextForm";
import { useSessionStore } from "@/stores/sessionStore";
import { useUIStore } from "@/stores/uiStore";
import { api } from "@/services/api";

export function IntakePage() {
  const {
    patientProfile,
    symptoms,
    loading,
    error,
    setLoading,
    setError,
    setSessionResponse,
  } = useSessionStore();
  const setStep = useUIStore((s) => s.setStep);

  const canSubmit = symptoms.length > 0;

  const handleStart = async () => {
    if (!canSubmit) return;
    setLoading(true);
    setError(null);
    try {
      const res = await api.startSession({
        patient_profile: patientProfile,
        symptoms,
      });
      setSessionResponse(res);
      if (res.status === "escalated") {
        setStep("results");
      } else {
        setStep("assessment");
      }
    } catch (e: any) {
      setError(e.message || "Failed to start session");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <ProgressStepper current="intake" />

      <div className="mt-8 space-y-6">
        <Card>
          <PatientContextForm />
        </Card>

        <Card>
          <h3 className="text-base font-semibold text-gray-800 mb-1">
            What symptoms are you experiencing?
          </h3>
          <p className="text-sm text-gray-500 mb-4">
            Select all symptoms that apply. You can search or browse the list.
          </p>
          <SymptomSelector />
        </Card>

        {error && (
          <Alert variant="error" title="Error">
            {error}
          </Alert>
        )}

        <div className="flex justify-end">
          <Button
            size="lg"
            disabled={!canSubmit}
            loading={loading}
            onClick={handleStart}
          >
            Start Assessment
            <ArrowRight className="h-5 w-5 ml-2" />
          </Button>
        </div>
      </div>
    </div>
  );
}
