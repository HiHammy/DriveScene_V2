# PDF and figure generation code

This is the **document construction code**, not the perception or forecasting algorithms themselves. It is the Python and LaTeX source used to turn research text, numerical results and figures into the finished PDF reports. Use this page when you want to change a section, regenerate a chart, or rebuild a report. The existing PDFs remain the authoritative reports; use [source code by phase](SOURCE_CODE.md) for algorithm implementations.

**11 primary report builders** are present. The earlier report-source preservation manifest contains **106 byte-verified support files**, including **61 source scripts/LaTeX/build files**. The expanded code navigator identifies 115 report/visual entries (111 distinct file contents), including 102 Python files importing Matplotlib; most older reports were created using Matplotlib, not ReportLab. These wider plotting counts include diagnostics that are not necessarily PDF dependencies.

| Phase | Main PDF-building file | Supporting files | Raw numerical data |
|---:|---|---|---|
| 1 | [export_phase1_study_guide.py](../src/v2/export_phase1_study_guide.py) | [Generation code](phases/phase-01/Report_Source.md) | [Raw data](phases/phase-01/Data_and_Results.md) |
| 2 | [export_phase2_study_guide.py](../src/v2/export_phase2_study_guide.py) | [Generation code](phases/phase-02/Report_Source.md) | [Raw data](phases/phase-02/Data_and_Results.md) |
| 3 | [export_phase3_study_guide.py](../src/v2/export_phase3_study_guide.py) | [Generation code](phases/phase-03/Report_Source.md) | [Raw data](phases/phase-03/Data_and_Results.md) |
| 4 | [export_phase4_study_guide.py](../src/v2/export_phase4_study_guide.py) | [Generation code](phases/phase-04/Report_Source.md) | [Raw data](phases/phase-04/Data_and_Results.md) |
| 5 | [export_phase5_approved_study_guide.py](../src/v2/export_phase5_approved_study_guide.py) | [Generation code](phases/phase-05/Report_Source.md) | [Raw data](phases/phase-05/Data_and_Results.md) |
| 6 | [export_phase6_approved_study_guide.py](../src/v2/export_phase6_approved_study_guide.py) | [Generation code](phases/phase-06/Report_Source.md) | [Raw data](phases/phase-06/Data_and_Results.md) |
| 7 | [export_phase7_approved_study_guide.py](../src/v2/export_phase7_approved_study_guide.py) | [Generation code](phases/phase-07/Report_Source.md) | [Raw data](phases/phase-07/Data_and_Results.md) |
| 8 | [export_phase8_study_guide.py](../src/v2/export_phase8_study_guide.py) | [Generation code](phases/phase-08/Report_Source.md) | [Raw data](phases/phase-08/Data_and_Results.md) |
| 9 | [build_guide.py](phases/phase-09/report_source/build_guide.py) | [Generation code](phases/phase-09/Report_Source.md) | [Raw data](phases/phase-09/Data_and_Results.md) |
| 10 | [build_phase10_report_v2.py](phases/phase-10/report_source/build_phase10_report_v2.py) | [Generation code](phases/phase-10/Report_Source.md) | [Raw data](phases/phase-10/Data_and_Results.md) |
| 11 | [main.tex](phases/phase-11/report_source/main.tex) | [Generation code](phases/phase-11/Report_Source.md) | [Raw data](phases/phase-11/Data_and_Results.md) |

## Supporting code and build requirements

[Complete phase-specific source navigator](SOURCE_CODE.md) includes report builders, figure-generation scripts, chart helpers and archived variants, grouped by stage. [Exact report source manifest](REPORT_SOURCE_MANIFEST.csv) and [complete source catalog](SOURCE_INDEX.csv).

Phase 9 uses PyMuPDF and pdfLaTeX-rendered equation assets; the final Phase 10 builder uses Matplotlib PdfPages. Phase 11 is modular LaTeX: edit the relevant section and recompile the report; Phase 1–10 primary report builders are Python. The earlier builders can still require original figure folders, source data, fonts, packages and hard-coded machine-specific paths. No clean rebuild of all 11 PDFs has been attempted in this packaging change.


## Local source dependencies

The editable Phase 10 report source retains original relative references to the workstation figure atlas (originally DriveScene_Phase10_Final_Figure_Atlas_20261218_v3). These source-only references are not all resolvable from the GitHub checkout. Use the published [Phase 10 technical report](phases/phase-10/Technical_Report.pdf) and [visual gallery](phases/phase-10/Visuals.md) for reading; rebuilding the precise source requires the local atlas and other original report inputs. Historical recovered logs may also refer to files not released here. These dependencies predate the root-folder cleanup.
