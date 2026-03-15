import React from "react";
import type { PossibleCondition } from "@/types";
import { Badge, likelihoodToBadgeVariant } from "@/components/ui/Badge";
import { AlertTriangle, Info } from "lucide-react";

export function ConditionCard({ condition }: { condition: PossibleCondition }) {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
      <div className="flex items-start justify-between gap-3 mb-2">
        <h4 className="font-semibold text-gray-900 flex items-center gap-2">
          {condition.is_serious && (
            <AlertTriangle className="h-4 w-4 text-caution-500" />
          )}
          {condition.name}
        </h4>
        <Badge variant={likelihoodToBadgeVariant(condition.likelihood)}>
          {condition.likelihood.replace(/_/g, " ")}
        </Badge>
      </div>
      <p className="text-sm text-gray-600 mb-3">{condition.reasoning}</p>
      {condition.matching_symptoms.length > 0 && (
        <div className="flex flex-wrap gap-1.5 mb-3">
          {condition.matching_symptoms.map((s) => (
            <span
              key={s}
              className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full"
            >
              {s.replace(/_/g, " ")}
            </span>
          ))}
        </div>
      )}
      {condition.seek_care_note && (
        <div className="flex items-start gap-2 text-xs text-clinical-700 bg-clinical-50 p-2.5 rounded-lg">
          <Info className="h-3.5 w-3.5 mt-0.5 flex-shrink-0" />
          {condition.seek_care_note}
        </div>
      )}
    </div>
  );
}
