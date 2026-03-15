import React, { useState } from "react";
import { Search, X, Plus } from "lucide-react";
import { SYMPTOM_CATALOG } from "@/types";
import { useSessionStore } from "@/stores/sessionStore";

export function SymptomSelector() {
  const { symptoms, addSymptom, removeSymptom } = useSessionStore();
  const [search, setSearch] = useState("");

  const selectedCodes = new Set(symptoms.map((s) => s.symptom_code));
  const filtered = SYMPTOM_CATALOG.filter(
    (s) =>
      s.label.toLowerCase().includes(search.toLowerCase()) &&
      !selectedCodes.has(s.code)
  );
  const common = filtered.filter((s) => s.common);
  const other = filtered.filter((s) => !s.common);

  return (
    <div>
      {symptoms.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-4">
          {symptoms.map((s) => (
            <span
              key={s.symptom_code}
              className="inline-flex items-center gap-1 bg-clinical-100 text-clinical-800 px-3 py-1 rounded-full text-sm font-medium"
            >
              {SYMPTOM_CATALOG.find((c) => c.code === s.symptom_code)?.label || s.symptom_code}
              <button
                onClick={() => removeSymptom(s.symptom_code)}
                className="hover:text-clinical-600"
                aria-label={`Remove ${s.symptom_code}`}
              >
                <X className="h-3.5 w-3.5" />
              </button>
            </span>
          ))}
        </div>
      )}
      <div className="relative mb-4">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
        <input
          type="text"
          placeholder="Search symptoms..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full pl-10 pr-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
        />
      </div>
      {common.length > 0 && (
        <>
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-2">
            Common symptoms
          </p>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 mb-4">
            {common.map((s) => (
              <button
                key={s.code}
                onClick={() =>
                  addSymptom({ symptom_code: s.code, description: s.label })
                }
                className="flex items-center gap-2 px-3 py-2 text-sm border border-gray-200 rounded-lg hover:bg-clinical-50 hover:border-clinical-300 transition-colors text-left"
              >
                <Plus className="h-3.5 w-3.5 text-clinical-500 flex-shrink-0" />
                {s.label}
              </button>
            ))}
          </div>
        </>
      )}
      {other.length > 0 && (
        <>
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide mb-2">
            Other symptoms
          </p>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {other.map((s) => (
              <button
                key={s.code}
                onClick={() =>
                  addSymptom({ symptom_code: s.code, description: s.label })
                }
                className="flex items-center gap-2 px-3 py-2 text-sm border border-gray-200 rounded-lg hover:bg-clinical-50 hover:border-clinical-300 transition-colors text-left"
              >
                <Plus className="h-3.5 w-3.5 text-gray-400 flex-shrink-0" />
                {s.label}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
