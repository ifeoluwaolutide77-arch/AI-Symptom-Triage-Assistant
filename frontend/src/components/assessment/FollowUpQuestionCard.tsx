import React, { useState } from "react";
import type { FollowUpQuestion } from "@/types";
import { AlertTriangle } from "lucide-react";

interface Props {
  question: FollowUpQuestion;
  onAnswer: (value: string | string[]) => void;
  currentAnswer?: string | string[];
}

export function FollowUpQuestionCard({ question, onAnswer, currentAnswer }: Props) {
  const [freeText, setFreeText] = useState((typeof currentAnswer === "string" ? currentAnswer : "") || "");
  const [multiSelect, setMultiSelect] = useState<string[]>(
    Array.isArray(currentAnswer) ? currentAnswer : []
  );

  const handleMulti = (opt: string) => {
    const next = multiSelect.includes(opt)
      ? multiSelect.filter((v) => v !== opt)
      : [...multiSelect, opt];
    setMultiSelect(next);
    onAnswer(next);
  };

  return (
    <div className="bg-white border border-gray-200 rounded-xl p-5 shadow-sm">
      <div className="flex items-start gap-2 mb-3">
        {question.is_safety_critical && (
          <AlertTriangle className="h-4 w-4 text-caution-500 mt-0.5 flex-shrink-0" />
        )}
        <p className="text-sm font-medium text-gray-800">{question.question_text}</p>
      </div>
      {question.help_text && (
        <p className="text-xs text-gray-500 mb-3 ml-6">{question.help_text}</p>
      )}

      {question.question_type === "yes_no" && question.options && (
        <div className="flex flex-wrap gap-2 ml-6">
          {question.options.map((opt) => (
            <button
              key={opt}
              onClick={() => onAnswer(opt)}
              className={`px-4 py-2 rounded-lg text-sm font-medium border transition-colors ${
                currentAnswer === opt
                  ? "bg-clinical-600 text-white border-clinical-600"
                  : "bg-white text-gray-700 border-gray-300 hover:bg-gray-50"
              }`}
            >
              {opt}
            </button>
          ))}
        </div>
      )}

      {question.question_type === "single_choice" && question.options && (
        <div className="space-y-2 ml-6">
          {question.options.map((opt) => (
            <label
              key={opt}
              className={`flex items-center gap-3 p-2.5 rounded-lg border cursor-pointer transition-colors ${
                currentAnswer === opt
                  ? "bg-clinical-50 border-clinical-400"
                  : "bg-white border-gray-200 hover:bg-gray-50"
              }`}
            >
              <input
                type="radio"
                name={question.question_id}
                checked={currentAnswer === opt}
                onChange={() => onAnswer(opt)}
                className="h-4 w-4 text-clinical-600 focus:ring-clinical-400"
              />
              <span className="text-sm text-gray-700">{opt}</span>
            </label>
          ))}
        </div>
      )}

      {question.question_type === "multi_choice" && question.options && (
        <div className="space-y-2 ml-6">
          {question.options.map((opt) => (
            <label
              key={opt}
              className={`flex items-center gap-3 p-2.5 rounded-lg border cursor-pointer transition-colors ${
                multiSelect.includes(opt)
                  ? "bg-clinical-50 border-clinical-400"
                  : "bg-white border-gray-200 hover:bg-gray-50"
              }`}
            >
              <input
                type="checkbox"
                checked={multiSelect.includes(opt)}
                onChange={() => handleMulti(opt)}
                className="h-4 w-4 text-clinical-600 rounded focus:ring-clinical-400"
              />
              <span className="text-sm text-gray-700">{opt}</span>
            </label>
          ))}
        </div>
      )}

      {question.question_type === "numeric" && (
        <div className="ml-6">
          <input
            type="number"
            min="0"
            max="10"
            value={typeof currentAnswer === "string" ? currentAnswer : ""}
            onChange={(e) => onAnswer(e.target.value)}
            placeholder="Enter a number"
            className="w-32 px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
          />
        </div>
      )}

      {question.question_type === "free_text" && (
        <div className="ml-6">
          <input
            type="text"
            value={freeText}
            onChange={(e) => {
              setFreeText(e.target.value);
              onAnswer(e.target.value);
            }}
            placeholder="Type your answer..."
            className="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-clinical-400 focus:border-clinical-400 outline-none"
          />
        </div>
      )}
    </div>
  );
}
