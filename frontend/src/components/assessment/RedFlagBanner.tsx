import React from "react";
import { AlertCircle, Phone } from "lucide-react";
import type { RedFlagResult } from "@/types";

interface Props {
  redFlags: RedFlagResult[];
  escalation?: { level: string; message: string } | null;
}

export function RedFlagBanner({ redFlags, escalation }: Props) {
  if (redFlags.length === 0 && !escalation) return null;

  const isEmergency = escalation?.level === "emergency_now" || redFlags.some(r => r.severity === "emergency_now");

  return (
    <div
      className={`rounded-xl p-5 border-2 ${
        isEmergency
          ? "bg-danger-50 border-danger-500"
          : "bg-caution-50 border-caution-500"
      }`}
      role="alert"
    >
      <div className="flex items-start gap-3">
        <AlertCircle
          className={`h-7 w-7 flex-shrink-0 ${
            isEmergency ? "text-danger-700" : "text-caution-700"
          }`}
        />
        <div className="flex-1">
          <h3
            className={`text-lg font-bold mb-2 ${
              isEmergency ? "text-danger-800" : "text-caution-700"
            }`}
          >
            {isEmergency
              ? "Seek Emergency Care Immediately"
              : "Urgent Medical Review Recommended"}
          </h3>
          {escalation && (
            <p className="text-sm font-medium text-gray-800 mb-3">
              {escalation.message}
            </p>
          )}
          {redFlags.map((rf) => (
            <div key={rf.rule_id} className="mb-3 last:mb-0">
              <p className="text-sm text-gray-800">{rf.user_message}</p>
              <p className="text-xs text-gray-600 mt-1">
                <span className="font-medium">Recommended action:</span>{" "}
                {rf.recommended_action}
              </p>
            </div>
          ))}
          {isEmergency && (
            <div className="mt-4 flex items-center gap-2 text-danger-700 font-semibold text-sm">
              <Phone className="h-4 w-4" />
              Call your local emergency number (e.g. 911 / 999 / 112) now
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
