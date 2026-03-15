import React, { useState } from "react";
import type { OTCRecommendation } from "@/types";
import { Pill, AlertTriangle, ChevronDown, ChevronUp, Heart } from "lucide-react";

export function OTCSuggestionCard({ suggestion }: { suggestion: OTCRecommendation }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
      <div className="flex items-start gap-3 mb-3">
        <Pill className="h-5 w-5 text-clinical-500 mt-0.5 flex-shrink-0" />
        <div className="flex-1">
          <h4 className="font-semibold text-gray-900">{suggestion.category_label}</h4>
          <p className="text-sm text-gray-600 mt-1">{suggestion.purpose}</p>
        </div>
      </div>

      <div className="ml-8 space-y-2">
        <div>
          <span className="text-xs font-medium text-gray-500 uppercase">Examples: </span>
          <span className="text-sm text-gray-700">{suggestion.examples.join(", ")}</span>
        </div>

        {suggestion.non_drug_advice.length > 0 && (
          <div className="flex items-start gap-2 text-sm text-safe-700 bg-safe-50 p-2.5 rounded-lg">
            <Heart className="h-4 w-4 mt-0.5 flex-shrink-0" />
            <div>
              <span className="font-medium">Non-drug advice: </span>
              {suggestion.non_drug_advice.join("; ")}
            </div>
          </div>
        )}

        <button
          onClick={() => setExpanded(!expanded)}
          className="flex items-center gap-1 text-xs text-clinical-600 hover:text-clinical-700 font-medium"
        >
          {expanded ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
          {expanded ? "Show less" : "Important cautions & details"}
        </button>

        {expanded && (
          <div className="space-y-3 pt-2 border-t border-gray-100">
            {suggestion.major_cautions.length > 0 && (
              <div>
                <div className="flex items-center gap-1 text-xs font-medium text-caution-700 mb-1">
                  <AlertTriangle className="h-3 w-3" />
                  Cautions
                </div>
                <ul className="list-disc list-inside text-xs text-gray-600 space-y-0.5">
                  {suggestion.major_cautions.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              </div>
            )}

            {suggestion.seek_care_triggers.length > 0 && (
              <div>
                <p className="text-xs font-medium text-gray-700 mb-1">
                  Stop self-treatment and see a doctor if:
                </p>
                <ul className="list-disc list-inside text-xs text-gray-600 space-y-0.5">
                  {suggestion.seek_care_triggers.map((t, i) => (
                    <li key={i}>{t}</li>
                  ))}
                </ul>
              </div>
            )}

            <p className="text-xs text-gray-500 italic">{suggestion.label_note}</p>
          </div>
        )}
      </div>
    </div>
  );
}
