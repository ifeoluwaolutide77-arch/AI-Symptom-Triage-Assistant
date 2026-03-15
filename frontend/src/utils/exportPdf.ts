import html2canvas from "html2canvas";
import jsPDF from "jspdf";

export async function exportToPdf(
  elementId: string,
  filename = "consultation-summary.pdf"
): Promise<void> {
  const element = document.getElementById(elementId);
  if (!element) return;

  const canvas = await html2canvas(element, {
    scale: 2,
    useCORS: true,
    logging: false,
    backgroundColor: "#ffffff",
  });

  const imgData = canvas.toDataURL("image/png");
  const pdf = new jsPDF("p", "mm", "a4");
  const pageWidth = pdf.internal.pageSize.getWidth();
  const pageHeight = pdf.internal.pageSize.getHeight();
  const imgWidth = pageWidth - 20;
  const imgHeight = (canvas.height * imgWidth) / canvas.width;

  let yOffset = 10;
  let remainingHeight = imgHeight;

  while (remainingHeight > 0) {
    pdf.addImage(
      imgData,
      "PNG",
      10,
      yOffset - (imgHeight - remainingHeight),
      imgWidth,
      imgHeight
    );
    remainingHeight -= pageHeight - 20;
    if (remainingHeight > 0) {
      pdf.addPage();
      yOffset = 10;
    }
  }

  pdf.save(filename);
}
