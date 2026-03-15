import type { ConsultationSummary } from "@/types";

export function summaryToText(summary: ConsultationSummary): string {
  const lines: string[] = [];
  const hr = "─".repeat(50);

  lines.push("AI SYMPTOM TRIAGE ASSISTANT");
  lines.push("Consultation Summary");
  lines.push(`Generated: ${new Date(summary.generated_at).toLocaleString()}`);
  lines.push(`Session: ${summary.session_id}`);
  lines.push(hr);

  lines.push("\nPATIENT CONTEXT");
  const ctx = summary.patient_context;
  if (ctx.age_bracket) lines.push(`  Age group: ${ctx.age_bracket}`);
  if (ctx.sex_at_birth) lines.push(`  Sex at birth: ${ctx.sex_at_birth}`);
  if (ctx.is_pregnant) lines.push("  Pregnant: Yes");
  if (ctx.is_immunocompromised) lines.push("  Immunocompromised: Yes");
  if (Array.isArray(ctx.known_allergies) && ctx.known_allergies.length)
    lines.push(`  Allergies: ${(ctx.known_allergies as string[]).join(", ")}`);
  if (Array.isArray(ctx.chronic_conditions) && ctx.chronic_conditions.length)
    lines.push(
      `  Chronic conditions: ${(ctx.chronic_conditions as string[]).join(", ")}`
    );
  if (Array.isArray(ctx.current_medications) && ctx.current_medications.length)
    lines.push(
      `  Medications: ${(ctx.current_medications as string[]).join(", ")}`
    );

  lines.push(`\n${hr}`);
  lines.push("\nPRESENTING SYMPTOMS");
  for (const s of summary.presenting_symptoms) {
    const desc = (s as Record<string, unknown>).description || (s as Record<string, unknown>).symptom_code;
    lines.push(`  - ${desc}`);
  }

  if (summary.follow_up_responses.length > 0) {
    lines.push(`\n${hr}`);
    lines.push("\nFOLLOW-UP RESPONSES");
    for (const r of summary.follow_up_responses) {
      const rec = r as Record<string, unknown>;
      lines.push(`  Q: ${rec.question_id}`);
      lines.push(`  A: ${rec.answer}`);
    }
  }

  lines.push(`\n${hr}`);
  lines.push("\nTRIAGE DISPOSITION");
  const disp = summary.triage_disposition as Record<string, unknown>;
  lines.push(`  Level: ${disp.level}`);
  lines.push(`  ${disp.headline}`);
  lines.push(`  ${disp.explanation}`);

  if (!summary.red_flags_absent) {
    lines.push(`\n${hr}`);
    lines.push("\nRED FLAGS IDENTIFIED");
    for (const rf of summary.red_flags_identified) {
      const rec = rf as Record<string, unknown>;
      lines.push(`  [${rec.severity}] ${rec.name}`);
      lines.push(`  ${rec.message}`);
      lines.push(`  Action: ${rec.action}`);
    }
  }

  if (summary.possible_conditions.length > 0) {
    lines.push(`\n${hr}`);
    lines.push("\nPOSSIBLE CONDITIONS CONSIDERED");
    for (const c of summary.possible_conditions) {
      const rec = c as Record<string, unknown>;
      lines.push(`  - ${rec.name} (${rec.likelihood})`);
      lines.push(`    ${rec.reasoning}`);
    }
  }

  if (summary.otc_suggestions.length > 0) {
    lines.push(`\n${hr}`);
    lines.push("\nOTC / SELF-CARE SUGGESTIONS");
    for (const s of summary.otc_suggestions) {
      const rec = s as Record<string, unknown>;
      lines.push(`  - ${rec.category_label}: ${rec.purpose}`);
    }
  }

  if (summary.safety_net_advice.length > 0) {
    lines.push(`\n${hr}`);
    lines.push("\nSAFETY-NET ADVICE");
    for (const a of summary.safety_net_advice) {
      lines.push(`  - ${a}`);
    }
  }

  lines.push(`\n${hr}`);
  lines.push("\nDISCLAIMER");
  lines.push(summary.disclaimer);

  return lines.join("\n");
}

export async function copyTextToClipboard(text: string): Promise<void> {
  await navigator.clipboard.writeText(text);
}
