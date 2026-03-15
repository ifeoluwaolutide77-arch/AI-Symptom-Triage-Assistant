import { useSessionStore } from "@/stores/sessionStore";
import { exportToPdf } from "@/utils/exportPdf";
import { summaryToText, copyTextToClipboard } from "@/utils/exportText";

export function useExport() {
  const summary = useSessionStore((s) => s.summary);

  const downloadPdf = () => exportToPdf("summary-content");

  const copyText = async () => {
    if (!summary) return;
    const text = summaryToText(summary);
    await copyTextToClipboard(text);
  };

  const printSummary = () => window.print();

  const exportJson = () => {
    if (!summary) return;
    const blob = new Blob([JSON.stringify(summary, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `triage-summary-${summary.session_id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return { downloadPdf, copyText, printSummary, exportJson };
}
