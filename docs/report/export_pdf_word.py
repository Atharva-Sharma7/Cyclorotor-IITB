"""Open Stage2_CycloProp_Report.docx in Word (hidden), update the contents list and page fields,
save the .docx, and export the PDF.   python docs/report/export_pdf_word.py [src.docx] [dst.pdf]"""
import os, sys
import win32com.client as win32

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "docs", "report", "Stage2_CycloProp_Report.docx")
DST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "docs", "report", "Stage2_CycloProp_Report.pdf")

word = win32.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    doc = word.Documents.Open(os.path.abspath(SRC), ReadOnly=False, AddToRecentFiles=False)
    doc.Repaginate()
    for i in range(1, doc.TablesOfContents.Count + 1):
        doc.TablesOfContents(i).Update()
    doc.Fields.Update()
    for s in range(1, doc.Sections.Count + 1):
        for h in range(1, 4):
            doc.Sections(s).Footers(h).Range.Fields.Update()
    doc.Save()
    doc.ExportAsFixedFormat(os.path.abspath(DST), 17)
    print("pages", doc.ComputeStatistics(2))
    doc.Close(False)
finally:
    word.Quit()
print("pdf", DST)
