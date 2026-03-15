import React, { useState } from "react";
import { X, Plus } from "lucide-react";
import { useSessionStore } from "@/stores/sessionStore";
import type { AgeBracket, SexAtBirth } from "@/types";

const AGE_OPTIONS: { value: AgeBracket; label: string }[] = [
  { value: "infant_0_1", label: "Infant (0–1 year)" },
  { value: "toddler_1_3", label: "Toddler (1–3 years)" },
  { value: "child_4_11", label: "Child (4–11 years)" },
  { value: "adolescent_12_17", label: "Adolescent (12–17 years)" },
  { value: "adult_18_39", label: "Adult (18–39 years)" },
  { value: "adult_40_64", label: "Adult (40–64 years)" },
  { value: "elderly_65_plus", label: "Elderly (65+ years)" },
];

const SEX_OPTIONS: { value: SexAtBirth; label: string }[] = [
  { value: "female", label: "Female" },
  { value: "male", label: "Male" },
  { value: "intersex", label: "Intersex" },
  { value: "prefer_not_to_say", label: "Prefer not to say" },
];

function TagInput({
  label,
  values,
  onChange,
  placeholder,
}: {
  label: string;
  values: string[];
  onChange: (v: string[]) => void;
  placeholder?: string;
}) {
  const [input, setInput] = useState("");

  const add = () => {
    const trimmed = input.trim();
    if (trimmed && !values.includes(trimmed)) {
      onChange([...values, trimmed]);
    }
    setInput("");
  };

  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">
        {label}
      </label>
      <div className="flex gap-2 mb-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), add())}
          placeholder={placeholder}
          className="flex-1 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
        />
        <button
          type="button"
          onClick={add}
          className="px-3 py-2 bg-clinical-50 text-clinical-600 rounded-lg hover:bg-clinical-100 transition-colors"
        >
          <Plus className="h-4 w-4" />
        </button>
      </div>
      {values.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {values.map((v) => (
            <span
              key={v}
              className="inline-flex items-center gap-1 bg-gray-100 text-gray-700 px-2 py-0.5 rounded-full text-xs"
            >
              {v}
              <button
                type="button"
                onClick={() => onChange(values.filter((x) => x !== v))}
              >
                <X className="h-3 w-3" />
              </button>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

export function PatientContextForm() {
  const { patientProfile, setPatientProfile } = useSessionStore();

  const showPregnancy =
    patientProfile.sex_at_birth === "female" ||
    patientProfile.sex_at_birth === "intersex";

  return (
    <div className="space-y-5">
      <h3 className="text-base font-semibold text-gray-800">
        Patient Information
      </h3>
      <p className="text-sm text-gray-500">
        This information helps us tailor questions and assess safety
        considerations.
      </p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Age group
          </label>
          <select
            value={patientProfile.age_bracket}
            onChange={(e) =>
              setPatientProfile({
                age_bracket: e.target.value as AgeBracket,
              })
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
          >
            {AGE_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Sex at birth
          </label>
          <select
            value={patientProfile.sex_at_birth}
            onChange={(e) =>
              setPatientProfile({
                sex_at_birth: e.target.value as SexAtBirth,
              })
            }
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
          >
            {SEX_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>
                {o.label}
              </option>
            ))}
          </select>
        </div>
      </div>

      {showPregnancy && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="flex items-center gap-3">
            <input
              type="checkbox"
              id="pregnant"
              checked={patientProfile.is_pregnant || false}
              onChange={(e) =>
                setPatientProfile({ is_pregnant: e.target.checked })
              }
              className="h-4 w-4 text-clinical-600 border-gray-300 rounded focus:ring-clinical-400"
            />
            <label htmlFor="pregnant" className="text-sm text-gray-700">
              Currently pregnant
            </label>
          </div>
          <div className="flex items-center gap-3">
            <input
              type="checkbox"
              id="breastfeeding"
              checked={patientProfile.is_breastfeeding || false}
              onChange={(e) =>
                setPatientProfile({ is_breastfeeding: e.target.checked })
              }
              className="h-4 w-4 text-clinical-600 border-gray-300 rounded focus:ring-clinical-400"
            />
            <label htmlFor="breastfeeding" className="text-sm text-gray-700">
              Currently breastfeeding
            </label>
          </div>
        </div>
      )}

      <div className="flex items-center gap-3">
        <input
          type="checkbox"
          id="immunocompromised"
          checked={patientProfile.is_immunocompromised}
          onChange={(e) =>
            setPatientProfile({ is_immunocompromised: e.target.checked })
          }
          className="h-4 w-4 text-clinical-600 border-gray-300 rounded focus:ring-clinical-400"
        />
        <label htmlFor="immunocompromised" className="text-sm text-gray-700">
          Immunocompromised (e.g. chemotherapy, HIV, transplant,
          immunosuppressants)
        </label>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">
          Temperature (°C) — if known
        </label>
        <input
          type="number"
          step="0.1"
          min="30"
          max="45"
          placeholder="e.g. 37.5"
          value={patientProfile.temperature_celsius ?? ""}
          onChange={(e) =>
            setPatientProfile({
              temperature_celsius: e.target.value
                ? parseFloat(e.target.value)
                : null,
            })
          }
          className="w-40 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
        />
      </div>

      <TagInput
        label="Known allergies"
        values={patientProfile.known_allergies}
        onChange={(v) => setPatientProfile({ known_allergies: v })}
        placeholder="e.g. Penicillin, Aspirin"
      />

      <TagInput
        label="Chronic conditions"
        values={patientProfile.chronic_conditions}
        onChange={(v) => setPatientProfile({ chronic_conditions: v })}
        placeholder="e.g. Asthma, Diabetes"
      />

      <TagInput
        label="Current medications"
        values={patientProfile.current_medications}
        onChange={(v) => setPatientProfile({ current_medications: v })}
        placeholder="e.g. Metformin, Lisinopril"
      />

      <TagInput
        label="OTC treatments already tried"
        values={patientProfile.failed_otc_treatment}
        onChange={(v) => setPatientProfile({ failed_otc_treatment: v })}
        placeholder="e.g. Paracetamol, Ibuprofen"
      />
    </div>
  );
}
