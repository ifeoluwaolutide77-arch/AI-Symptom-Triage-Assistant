import React, { useState } from "react";
import { Printer, Download, Copy, Check, FileJson } from "lucide-react";
import { Button } from "@/components/ui/Button";

interface Props {
  onPrint: () => void;
  onDownloadPdf: () => void;
  onCopyText: () => Promise<void>;
  onExportJson?: () => void;
}

export function ExportControls({
  onPrint,
  onDownloadPdf,
  onCopyText,
  onExportJson,
}: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    await onCopyText();
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="flex flex-wrap gap-2 no-print">
      <Button variant="secondary" size="sm" onClick={onPrint}>
        <Printer className="h-4 w-4 mr-1.5" />
        Print
      </Button>
      <Button variant="secondary" size="sm" onClick={onDownloadPdf}>
        <Download className="h-4 w-4 mr-1.5" />
        Download PDF
      </Button>
      <Button variant="secondary" size="sm" onClick={handleCopy}>
        {copied ? (
          <Check className="h-4 w-4 mr-1.5 text-safe-500" />
        ) : (
          <Copy className="h-4 w-4 mr-1.5" />
        )}
        {copied ? "Copied" : "Copy Text"}
      </Button>
      {onExportJson && (
        <Button variant="ghost" size="sm" onClick={onExportJson}>
          <FileJson className="h-4 w-4 mr-1.5" />
          JSON
        </Button>
      )}
    </div>
  );
}
