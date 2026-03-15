import type {
  StartSessionRequest,
  StartSessionResponse,
  AnswerRequest,
  AnswerResponse,
  ConsultationSummary,
} from "@/types";

const BASE = "/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  startSession(data: StartSessionRequest): Promise<StartSessionResponse> {
    return request("/triage/start", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  submitAnswers(data: AnswerRequest): Promise<AnswerResponse> {
    return request("/triage/answer", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  completeSession(sessionId: string): Promise<AnswerResponse> {
    return request(`/triage/complete/${sessionId}`, { method: "POST" });
  },

  getSummary(sessionId: string): Promise<ConsultationSummary> {
    return request(`/triage/summary/${sessionId}`);
  },

  healthCheck(): Promise<{ status: string }> {
    return request("/health");
  },
};
