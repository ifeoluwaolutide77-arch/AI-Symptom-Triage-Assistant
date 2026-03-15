import { create } from "zustand";

export type AppStep =
  | "landing"
  | "disclaimer"
  | "intake"
  | "assessment"
  | "results"
  | "summary";

interface UIState {
  currentStep: AppStep;
  disclaimerAccepted: boolean;
  setStep: (step: AppStep) => void;
  acceptDisclaimer: () => void;
  reset: () => void;
}

export const useUIStore = create<UIState>((set) => ({
  currentStep: "landing",
  disclaimerAccepted: false,
  setStep: (step) => set({ currentStep: step }),
  acceptDisclaimer: () => set({ disclaimerAccepted: true, currentStep: "intake" }),
  reset: () =>
    set({ currentStep: "landing", disclaimerAccepted: false }),
}));
