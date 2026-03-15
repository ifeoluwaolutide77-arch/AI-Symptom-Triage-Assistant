import type { DispositionLevel } from "@/types";

export function formatDisposition(level: DispositionLevel): string {
  const map: Record<DispositionLevel, string> = {
    emergency_now: "Emergency — Seek Care Now",
    urgent_same_day: "Urgent — Same-Day Review",
    clinician_review_soon: "Clinician Review Soon",
    pharmacist_guided_self_care: "Pharmacist-Guided Self-Care",
    self_care_with_watchful_waiting: "Self-Care / Watchful Waiting",
  };
  return map[level] || level;
}

export function formatSymptomCode(code: string): string {
  return code
    .replace(/_/g, " ")
    .replace(/\b\w/g, (c) => c.toUpperCase());
}

export function formatTimestamp(iso: string): string {
  return new Date(iso).toLocaleString();
}
