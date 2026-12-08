"""Main Tkinter/TTK application shell for Resume & Keyword ATS Matcher Utility."""

from __future__ import annotations

import queue
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from src.core.ats_scorer import analyze_ats_match, compare_resume_variants
from src.core.document_parser import parse_document, parse_raw_text
from src.core.report_exporter import (
    export_action_plan_markdown,
    export_keyword_matrix_csv,
)
from src.gui.components.audit_preview import AuditPreviewComponent
from src.gui.components.keyword_matrix import KeywordMatrixComponent
from src.gui.components.score_dashboard import ScoreDashboard
from src.gui.components.toolbar import StudioToolbar
from src.gui.styles import Theme, configure_styles, score_color
from src.models.ats_models import AtsAnalysisResult, ParsedDocument, VariantComparison
from src.utils.logger import get_gui_log_queue, get_logger

logger = get_logger("gui.app")


DEMO_RESUME_TEXT = """Maya Lin
maya.lin@example.com | (206) 555-0184 | https://linkedin.com/in/mayalin | https://github.com/mayalin

Summary
Senior Backend & Cloud Platform Engineer with 7+ years of experience building high-throughput
Python microservices, REST API platforms, and containerized infrastructure on AWS.

Experience
Senior Software Engineer — Nimbus Data Systems (2021–Present)
- Architected Python and FastAPI microservices handling 15M daily requests at 99.97% availability.
- Migrated 14 legacy services to Docker and Kubernetes (k8s) on AWS, reducing compute spend by $210K/year.
- Built automated CI/CD release pipelines in GitHub Actions with pytest, cutting deployment lead time by 58%.
- Tuned PostgreSQL query plans and Redis caching, lowering P99 API latency from 290ms to 38ms.
- Led cross-functional collaboration and mentorship for 6 backend engineers across 3 squads.

Software Engineer — Meridian Analytics (2018–2021)
- Engineered Python ETL pipelines processing 600GB/day into SQL analytical warehouses with zero data loss.
- Established system design reviews, unit testing standards, and Prometheus/Grafana observability dashboards.
- Partnered with product leaders on stakeholder management and quarterly strategic planning.

Education
B.S. in Computer Science — University of Washington

Skills
Python, SQL, REST API, Microservices, System Design, Distributed Systems, CI/CD, Agile, Unit Testing,
Docker, Kubernetes, AWS, PostgreSQL, Redis, Linux, Git, GitHub Actions, FastAPI, pytest, Grafana, Prometheus,
Leadership, Cross-Functional Collaboration, Mentorship, Stakeholder Management, Problem Solving
"""

DEMO_JD_TEXT = """Senior Cloud Backend Engineer — Enterprise Platform Team

About the Role
We are hiring a Senior Cloud Backend Engineer to design resilient distributed systems and
scale our multi-tenant cloud platform.

Required Qualifications
- 5+ years of production software engineering with Python, SQL, and REST API design.
- Deep experience in Microservices, System Design, Distributed Systems, and CI/CD automation.
- Hands-on production experience with Docker, Kubernetes, Terraform, and AWS cloud infrastructure.
- Strong command of PostgreSQL, Redis, Kafka, and Linux server operations.
- Experience with GraphQL APIs and automated testing frameworks (pytest).
- AWS Certified Solutions Architect or CKA certification is strongly preferred.
- Proven Leadership, Cross-Functional Collaboration, and Stakeholder Management skills.
- Familiarity with SOC2 and HIPAA security compliance in cloud environments is a plus.
"""


def resolve_asset_path(relative_path: str) -> Path:
    """Resolve asset paths in both source checkout and PyInstaller frozen bundles."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base = Path(sys._MEIPASS)  # type: ignore[attr-defined]
    else:
        base = Path(__file__).resolve().parent.parent.parent
    return base / relative_path


class VariantComparatorDialog(tk.Toplevel):
    """Modal dialog displaying side-by-side A/B multi-resume comparison results."""

    def __init__(
        self,
        parent: tk.Misc,
        jd_name: str,
        comparisons: list[VariantComparison],
    ) -> None:
        super().__init__(parent)
        self.title("A/B Multi-Resume Variant Comparator")
        self.geometry("920x440")
        self.minsize(760, 340)
        self.configure(bg=Theme.BG_CANVAS)
        self.transient(parent)  # type: ignore[arg-type]
        self.grab_set()

        header = tk.Frame(self, bg=Theme.BG_PANEL, padx=14, pady=10)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text=f"Resume Variant Comparison  •  Target JD: {jd_name}",
            bg=Theme.BG_PANEL,
            fg=Theme.ACCENT_TEAL,
            font=Theme.FONT_TITLE,
        ).pack(anchor=tk.W)
        tk.Label(
            header,
            text="Variants ranked highest to lowest by weighted ATS match score.",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
        ).pack(anchor=tk.W, pady=(2, 0))

        body = tk.Frame(self, bg=Theme.BG_CANVAS, padx=14, pady=12)
        body.pack(fill=tk.BOTH, expand=True)

        cols = ("rank", "variant", "overall", "hard", "matched", "missing", "top_missing")
        tree = ttk.Treeview(body, columns=cols, show="headings", selectmode="browse")
        tree.heading("rank", text="Rank")
        tree.heading("variant", text="Resume Variant")
        tree.heading("overall", text="Overall ATS")
        tree.heading("hard", text="Hard Skills")
        tree.heading("matched", text="Matched")
        tree.heading("missing", text="Missing")
        tree.heading("top_missing", text="Top Missing Keywords")

        tree.column("rank", width=55, anchor=tk.CENTER)
        tree.column("variant", width=190, anchor=tk.W)
        tree.column("overall", width=95, anchor=tk.CENTER)
        tree.column("hard", width=95, anchor=tk.CENTER)
        tree.column("matched", width=75, anchor=tk.CENTER)
        tree.column("missing", width=75, anchor=tk.CENTER)
        tree.column("top_missing", width=290, anchor=tk.W)

        tree.tag_configure("STRONG", foreground=Theme.ACCENT_EMERALD)
        tree.tag_configure("MODERATE", foreground=Theme.ACCENT_AMBER)
        tree.tag_configure("LOW", foreground=Theme.ACCENT_CORAL)

        for idx, comp in enumerate(comparisons, start=1):
            tag = (
                "STRONG"
                if comp.overall_score >= 75.0
                else ("MODERATE" if comp.overall_score >= 50.0 else "LOW")
            )
            tree.insert(
                "",
                tk.END,
                values=(
                    f"#{idx}",
                    comp.variant_label,
                    f"{comp.overall_score:.1f}%",
                    f"{comp.hard_skill_score:.1f}%",
                    comp.matched_count,
                    comp.missing_count,
                    ", ".join(comp.top_missing) if comp.top_missing else "None",
                ),
                tags=(tag,),
            )

        vsb = ttk.Scrollbar(body, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        footer = tk.Frame(self, bg=Theme.BG_CANVAS, padx=14, pady=10)
        footer.pack(fill=tk.X)
        if comparisons:
            winner = comparisons[0]
            tk.Label(
                footer,
                text=f"Top Variant: {winner.variant_label} ({winner.overall_score:.1f}%)",
                bg=Theme.BG_CANVAS,
                fg=score_color(winner.overall_score),
                font=Theme.FONT_BODY_BOLD,
            ).pack(side=tk.LEFT)
        ttk.Button(
            footer,
            text="Close",
            style="Accent.TButton",
            command=self.destroy,
        ).pack(side=tk.RIGHT)


class ResumeAtsMatcherApp(tk.Tk):
    """High-DPI Windows ATS Resume Optimization Studio."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Resume & Keyword ATS Matcher Utility — Offline Studio")
        self.geometry("1460x900")
        self.minsize(1160, 720)

        self._apply_window_icon()
        configure_styles(self)

        self._resume_doc: ParsedDocument | None = None
        self._jd_doc: ParsedDocument | None = None
        self._last_result: AtsAnalysisResult | None = None

        self.status_var = tk.StringVar(
            value="Ready. Load a Resume & Job Description, or click 'Load Demo Resume & JD'."
        )

        self._build_shell()
        self._build_workspace()
        self._poll_log_queue()

    def _apply_window_icon(self) -> None:
        ico_path = resolve_asset_path("assets/app_icon.ico")
        if ico_path.exists():
            try:
                self.iconbitmap(default=str(ico_path))
            except tk.TclError:
                logger.debug("Could not apply iconbitmap from %s", ico_path)

    def _build_shell(self) -> None:
        self.toolbar = StudioToolbar(
            self,
            on_load_resume=self.on_load_resume,
            on_load_jd=self.on_load_jd,
            on_load_demo=self.on_load_demo,
            on_run_scan=self.on_run_scan,
            on_compare_variants=self.on_compare_variants,
            on_export_csv=self.on_export_csv,
            on_export_md=self.on_export_md,
        )
        self.toolbar.pack(side=tk.TOP, fill=tk.X)

        tk.Frame(self, height=1, bg=Theme.BORDER).pack(side=tk.TOP, fill=tk.X)

        self.dashboard = ScoreDashboard(self)
        self.dashboard.pack(side=tk.TOP, fill=tk.X)

        self.workspace_container = ttk.Frame(self, style="TFrame", padding=(12, 0, 12, 8))
        self.workspace_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Status bar
        status_bar = tk.Frame(self, bg=Theme.BG_PANEL, height=26)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Frame(status_bar, height=1, bg=Theme.BORDER).pack(side=tk.TOP, fill=tk.X)
        tk.Label(
            status_bar,
            textvariable=self.status_var,
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
            anchor="w",
            padx=12,
            pady=4,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _build_workspace(self) -> None:
        self.main_paned = ttk.PanedWindow(self.workspace_container, orient=tk.HORIZONTAL)
        self.main_paned.pack(fill=tk.BOTH, expand=True)

        # Left Pane: Dual Input Workspace (Resume & JD tabbed editors)
        self.input_panel = tk.Frame(
            self.main_paned,
            bg=Theme.BG_PANEL,
            highlightbackground=Theme.BORDER,
            highlightthickness=1,
        )
        self._build_input_pane(self.input_panel)
        self.main_paned.add(self.input_panel, weight=3)

        # Center Pane: Keyword Gap Matrix
        self.keyword_matrix = KeywordMatrixComponent(self.main_paned)
        self.main_paned.add(self.keyword_matrix, weight=4)

        # Right Pane: Structural ATS Audit & Highlighted Text Inspector
        self.audit_preview = AuditPreviewComponent(self.main_paned)
        self.main_paned.add(self.audit_preview, weight=4)

    def _build_input_pane(self, parent: tk.Frame) -> None:
        header = tk.Frame(parent, bg=Theme.BG_PANEL, padx=10, pady=8)
        header.pack(fill=tk.X)
        tk.Label(
            header,
            text="Input Workspace",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_PRIMARY,
            font=Theme.FONT_SUBTITLE,
        ).pack(side=tk.LEFT)
        tk.Label(
            header,
            text="Load files or paste/edit live",
            bg=Theme.BG_PANEL,
            fg=Theme.TEXT_DIM,
            font=Theme.FONT_SMALL,
        ).pack(side=tk.RIGHT)

        self.input_notebook = ttk.Notebook(parent)
        self.input_notebook.pack(fill=tk.BOTH, expand=True, padx=6, pady=(0, 6))

        # Resume editor tab
        resume_tab = tk.Frame(self.input_notebook, bg=Theme.BG_PANEL)
        self.input_notebook.add(resume_tab, text="📄 Resume Text")

        self.resume_meta_label = tk.Label(
            resume_tab,
            text="Source: Pasted Text (0 words)",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
            anchor="w",
            padx=8,
            pady=4,
        )
        self.resume_meta_label.pack(fill=tk.X, pady=(4, 4))

        self.resume_text = self._create_editor(resume_tab)

        # JD editor tab
        jd_tab = tk.Frame(self.input_notebook, bg=Theme.BG_PANEL)
        self.input_notebook.add(jd_tab, text="📋 Job Description")

        self.jd_meta_label = tk.Label(
            jd_tab,
            text="Source: Pasted Text (0 words)",
            bg=Theme.BG_ELEVATED,
            fg=Theme.TEXT_MUTED,
            font=Theme.FONT_SMALL,
            anchor="w",
            padx=8,
            pady=4,
        )
        self.jd_meta_label.pack(fill=tk.X, pady=(4, 4))

        self.jd_text = self._create_editor(jd_tab)

        # Quick footer button for instant live re-scan
        footer = tk.Frame(parent, bg=Theme.BG_PANEL, padx=8, pady=6)
        footer.pack(fill=tk.X)
        ttk.Button(
            footer,
            text="⚡ Live Re-Scan Edited Text",
            style="Accent.TButton",
            command=self.on_run_scan,
        ).pack(fill=tk.X)

    def _create_editor(self, parent: tk.Frame) -> tk.Text:
        wrap = tk.Frame(parent, bg=Theme.BG_INPUT)
        wrap.pack(fill=tk.BOTH, expand=True)
        txt = tk.Text(
            wrap,
            bg=Theme.BG_INPUT,
            fg=Theme.TEXT_PRIMARY,
            insertbackground=Theme.ACCENT_TEAL,
            selectbackground=Theme.BORDER,
            font=Theme.FONT_CODE,
            wrap=tk.WORD,
            relief="flat",
            padx=8,
            pady=8,
            undo=True,
        )
        vsb = ttk.Scrollbar(wrap, orient=tk.VERTICAL, command=txt.yview)
        txt.configure(yscrollcommand=vsb.set)
        txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        return txt

    def _poll_log_queue(self) -> None:
        log_q = get_gui_log_queue()
        try:
            while True:
                msg = log_q.get_nowait()
                self.status_var.set(msg)
        except queue.Empty:
            pass
        self.after(250, self._poll_log_queue)

    def _set_text_widget(self, widget: tk.Text, content: str) -> None:
        widget.delete("1.0", tk.END)
        widget.insert("1.0", content)

    def _get_current_resume_doc(self) -> ParsedDocument:
        editor_text = self.resume_text.get("1.0", tk.END).strip()
        if self._resume_doc and editor_text == self._resume_doc.raw_text.strip():
            return self._resume_doc
        label = self._resume_doc.file_name if self._resume_doc else "Pasted Resume"
        doc = parse_raw_text(editor_text, label=label)
        if self._resume_doc:
            doc.file_path = self._resume_doc.file_path
            doc.has_multi_column_layout = self._resume_doc.has_multi_column_layout
            doc.layout_warnings = list(self._resume_doc.layout_warnings)
        return doc

    def _get_current_jd_doc(self) -> ParsedDocument:
        editor_text = self.jd_text.get("1.0", tk.END).strip()
        if self._jd_doc and editor_text == self._jd_doc.raw_text.strip():
            return self._jd_doc
        label = self._jd_doc.file_name if self._jd_doc else "Pasted Job Description"
        return parse_raw_text(editor_text, label=label)

    # --- Toolbar Actions ---

    def on_load_resume(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Candidate Resume",
            filetypes=[
                ("Supported Resumes", "*.pdf *.docx *.txt *.md"),
                ("PDF Files", "*.pdf"),
                ("Word Documents", "*.docx"),
                ("Text / Markdown", "*.txt *.md"),
            ],
        )
        if not path:
            return
        try:
            doc = parse_document(path)
        except Exception as exc:
            messagebox.showerror("Failed to Parse Resume", str(exc))
            return

        self._resume_doc = doc
        self._set_text_widget(self.resume_text, doc.raw_text)
        trap_note = "  ⚠️ Multi-Column PDF Detected" if doc.has_multi_column_layout else ""
        self.resume_meta_label.configure(
            text=f"File: {doc.file_name} ({doc.file_type} • {doc.word_count} words){trap_note}",
            fg=Theme.ACCENT_CORAL if doc.has_multi_column_layout else Theme.ACCENT_TEAL,
        )
        self.input_notebook.select(0)
        self.status_var.set(f"Loaded resume: {doc.file_name} ({doc.word_count} words).")

        if self.jd_text.get("1.0", tk.END).strip():
            self.on_run_scan()

    def on_load_jd(self) -> None:
        path = filedialog.askopenfilename(
            title="Select Target Job Description",
            filetypes=[
                ("Supported Documents", "*.txt *.md *.pdf *.docx"),
                ("Text / Markdown", "*.txt *.md"),
                ("PDF Files", "*.pdf"),
                ("Word Documents", "*.docx"),
            ],
        )
        if not path:
            return
        try:
            doc = parse_document(path)
        except Exception as exc:
            messagebox.showerror("Failed to Parse Job Description", str(exc))
            return

        self._jd_doc = doc
        self._set_text_widget(self.jd_text, doc.raw_text)
        self.jd_meta_label.configure(
            text=f"File: {doc.file_name} ({doc.file_type} • {doc.word_count} words)",
            fg=Theme.ACCENT_TEAL,
        )
        self.input_notebook.select(1)
        self.status_var.set(f"Loaded Job Description: {doc.file_name} ({doc.word_count} words).")

        if self.resume_text.get("1.0", tk.END).strip():
            self.on_run_scan()

    def on_load_demo(self) -> None:
        self._resume_doc = parse_raw_text(DEMO_RESUME_TEXT, label="Maya_Lin_Resume_Demo.txt")
        self._jd_doc = parse_raw_text(DEMO_JD_TEXT, label="Senior_Cloud_Backend_JD.txt")

        self._set_text_widget(self.resume_text, self._resume_doc.raw_text)
        self._set_text_widget(self.jd_text, self._jd_doc.raw_text)

        self.resume_meta_label.configure(
            text=f"Demo: {self._resume_doc.file_name} ({self._resume_doc.word_count} words)",
            fg=Theme.ACCENT_TEAL,
        )
        self.jd_meta_label.configure(
            text=f"Demo: {self._jd_doc.file_name} ({self._jd_doc.word_count} words)",
            fg=Theme.ACCENT_TEAL,
        )
        self.on_run_scan()
        self.status_var.set("Loaded Demo Resume & JD and completed ATS scan.")

    def on_run_scan(self) -> None:
        resume_raw = self.resume_text.get("1.0", tk.END).strip()
        jd_raw = self.jd_text.get("1.0", tk.END).strip()

        if not resume_raw or not jd_raw:
            messagebox.showwarning(
                "Missing Input",
                "Please load or paste both a Resume and a Job Description (or click 'Load Demo Resume & JD').",
            )
            return

        resume_doc = self._get_current_resume_doc()
        jd_doc = self._get_current_jd_doc()

        self.resume_meta_label.configure(
            text=f"Active: {resume_doc.file_name} ({resume_doc.word_count} words)"
            + ("  ⚠️ Multi-Column PDF" if resume_doc.has_multi_column_layout else "")
        )
        self.jd_meta_label.configure(
            text=f"Active: {jd_doc.file_name} ({jd_doc.word_count} words)"
        )

        result = analyze_ats_match(resume_doc, jd_doc)
        self._last_result = result

        self.dashboard.update_result(result)
        self.keyword_matrix.set_matches(result.keyword_matches)
        self.audit_preview.update_audit(result.structural_checks)
        self.audit_preview.update_highlights(
            jd_doc.raw_text, resume_doc.raw_text, result.keyword_matches
        )

        self.status_var.set(
            f"ATS Scan Complete — Overall Score: {result.overall_score:.1f}% ({result.readiness_verdict}) "
            f"| Matched: {result.matched_count} | Missing: {result.missing_count}"
        )

    def on_compare_variants(self) -> None:
        jd_raw = self.jd_text.get("1.0", tk.END).strip()
        if not jd_raw:
            messagebox.showwarning(
                "Target JD Required",
                "Please load or paste a target Job Description first before comparing resume variants.",
            )
            return

        paths = filedialog.askopenfilenames(
            title="Select 2 or More Resume Variants to Compare",
            filetypes=[
                ("Supported Resumes", "*.pdf *.docx *.txt *.md"),
                ("PDF Files", "*.pdf"),
                ("Word Documents", "*.docx"),
                ("Text / Markdown", "*.txt *.md"),
            ],
        )
        if not paths:
            return

        docs: list[ParsedDocument] = []
        errors: list[str] = []
        for p in paths:
            try:
                docs.append(parse_document(p))
            except Exception as exc:
                errors.append(f"{Path(p).name}: {exc}")

        if errors:
            messagebox.showwarning(
                "Some Files Skipped",
                "Could not parse:\n" + "\n".join(errors),
            )
        if not docs:
            return

        jd_doc = self._get_current_jd_doc()
        comparisons = compare_resume_variants(docs, jd_doc)
        VariantComparatorDialog(self, jd_doc.file_name, comparisons)
        self.status_var.set(f"Compared {len(comparisons)} resume variants against {jd_doc.file_name}.")

    def on_export_csv(self) -> None:
        if not self._last_result:
            messagebox.showinfo("No Scan Results", "Run an ATS Scan before exporting CSV.")
            return

        save_path = filedialog.asksaveasfilename(
            title="Export Keyword Gap Matrix CSV",
            defaultextension=".csv",
            initialfile="ats_keyword_gap.csv",
            filetypes=[("CSV Spreadsheet", "*.csv")],
        )
        if not save_path:
            return

        try:
            out = export_keyword_matrix_csv(self._last_result, save_path)
            self.status_var.set(f"Exported Keyword Gap CSV: {out}")
            messagebox.showinfo("Export Complete", f"Saved Keyword Gap CSV to:\n{out}")
        except Exception as exc:
            messagebox.showerror("Export Failed", str(exc))

    def on_export_md(self) -> None:
        if not self._last_result:
            messagebox.showinfo("No Scan Results", "Run an ATS Scan before exporting an Action Plan.")
            return

        save_path = filedialog.asksaveasfilename(
            title="Export Tailoring Action Plan (Markdown)",
            defaultextension=".md",
            initialfile="ats_action_plan.md",
            filetypes=[("Markdown Document", "*.md")],
        )
        if not save_path:
            return

        try:
            out = export_action_plan_markdown(self._last_result, save_path)
            self.status_var.set(f"Exported Tailoring Action Plan: {out}")
            messagebox.showinfo("Export Complete", f"Saved Tailoring Action Plan to:\n{out}")
        except Exception as exc:
            messagebox.showerror("Export Failed", str(exc))
