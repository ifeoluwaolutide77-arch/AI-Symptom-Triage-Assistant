import React from "react";
import type { DispositionLevel, ConditionLikelihood } from "@/types";

type BadgeVariant = "emergency" | "urgent" | "caution" | "safe" | "neutral";

const variantClasses: Record<BadgeVariant, string> = {
  emergency: "bg-danger-100 text-danger-800 border-danger-500",
  urgent: "bg-caution-100 text-caution-700 border-caution-500",
  caution: "bg-yellow-50 text-yellow-800 border-yellow-400",
  safe: "bg-safe-100 text-safe-700 border-safe-500",
  neutral: "bg-gray-100 text-gray-700 border-gray-300",
};

interface BadgeProps {
  variant: BadgeVariant;
  children: React.ReactNode;
  className?: string;
}

export function Badge({ variant, children, className = "" }: BadgeProps) {
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${variantClasses[variant]} ${className}`}
    >
      {children}
    </span>
  );
}

export function dispositionToBadgeVariant(
  level: DispositionLevel
): BadgeVariant {
  switch (level) {
    case "emergency_now":
      return "emergency";
    case "urgent_same_day":
      return "urgent";
    case "clinician_review_soon":
      return "caution";
    case "pharmacist_guided_self_care":
      return "safe";
    case "self_care_with_watchful_waiting":
      return "safe";
    default:
      return "neutral";
  }
}

export function likelihoodToBadgeVariant(
  l: ConditionLikelihood
): BadgeVariant {
  switch (l) {
    case "high":
      return "urgent";
    case "moderate":
      return "caution";
    case "low_but_serious":
      return "emergency";
    case "possible":
      return "neutral";
    default:
      return "neutral";
  }
}
