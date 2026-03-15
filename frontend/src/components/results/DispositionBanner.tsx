import React from "react";
import type { TriageDisposition } from "@/types";
import { Badge, dispositionToBadgeVariant } from "@/components/ui/Badge";
import { Shield, AlertCircle, Clock, Stethoscope, Heart } from "lucide-react";

const ICONS: Record<string, React.ReactNode> = {
  emergency_now: <AlertCircle className="h-8 w-8 text-danger-700" />,
  urgent_same_day: <Clock className="h-8 w-8 text-caution-700" />,
  clinician_review_soon: <Stethoscope className="h-8 w-8 text-yellow-600" />,
  pharmacist_guided_self_care: <Shield className="h-8 w-8 text-clinical-600" />,
  self_care_with_watchful_waiting: <Heart className="h-8 w-8 text-safe-700" />,
};

const BG_CLASSES: Record<string, string> = {
  emergency_now: "bg-danger-50 border-danger-500",
  urgent_same_day: "bg-caution-50 border-caution-500",
  clinician_review_soon: "bg-yellow-50 border-yellow-400",
  pharmacist_guided_self_care: "bg-clinical-50 border-clinical-400",
  self_care_with_watchful_waiting: "bg-safe-50 border-safe-500",
};

export function DispositionBanner({ disposition }: { disposition: TriageDisposition }) {
  const bgClass = BG_CLASSES[disposition.level] || "bg-gray-50 border-gray-300";
  const icon = ICONS[disposition.level] || <Shield className="h-8 w-8 text-gray-500" />;

  return (
    <div className={`rounded-xl border-2 p-6 ${bgClass}`}>
      <div className="flex items-start gap-4">
        <div className="flex-shrink-0">{icon}</div>
        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <h3 className="text-xl font-bold text-gray-900">
              {disposition.headline}
            </h3>
            <Badge variant={dispositionToBadgeVariant(disposition.level)}>
              {disposition.level.replace(/_/g, " ")}
            </Badge>
          </div>
          <p className="text-sm text-gray-700 mb-4">{disposition.explanation}</p>
          {disposition.safety_net_advice.length > 0 && (
            <div className="bg-white/60 rounded-lg p-3">
              <p className="text-xs font-semibold text-gray-700 mb-1.5 uppercase tracking-wide">
                Safety-net advice
              </p>
              <ul className="space-y-1">
                {disposition.safety_net_advice.map((advice, i) => (
                  <li key={i} className="text-xs text-gray-600 flex items-start gap-1.5">
                    <span className="text-clinical-500 mt-0.5">•</span>
                    {advice}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
