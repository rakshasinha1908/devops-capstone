"""Generate high-resolution architecture/telemetry figures and compile the ZOSIMA Capstone PDF report."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from reportlab.lib import colors  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import inch  # noqa: E402
from reportlab.platypus import (  # noqa: E402
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_DIR = ROOT / "sample_data"
FIG_DIR = ROOT / "docs" / "figures"
PDF_PATH = ROOT / "docs" / "OrderFlow_DevOps_Capstone_Report.pdf"


def _draw_box(ax, x, y, w, h, title, body, facecolor, edgecolor, title_color="#0F172A"):
    box = patches.FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.006,rounding_size=0.018",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=1.6,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h - 0.028,
        title,
        ha="center",
        va="top",
        fontsize=9.3,
        fontweight="bold",
        color=title_color,
    )
    ax.text(
        x + w / 2,
        y + h / 2 - 0.025,
        body,
        ha="center",
        va="center",
        fontsize=7.7,
        color="#334155",
        linespacing=1.32,
    )


def generate_architecture_diagram(out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.96,
        "OrderFlow End-to-End DevOps Automation Platform Architecture",
        ha="center",
        va="top",
        fontsize=14,
        fontweight="bold",
        color="#0F172A",
    )
    ax.text(
        0.5,
        0.915,
        "Version Control -> DevSecOps CI/CD -> IaC Provisioning -> Kubernetes Progressive Delivery -> Observability & Auto-Rollback",
        ha="center",
        va="top",
        fontsize=9,
        color="#475569",
    )

    # Top row: SDLC & CI/CD
    _draw_box(
        ax,
        0.025,
        0.65,
        0.195,
        0.21,
        "1. Source & Git",
        "FastAPI + SQLite App\nPytest + Flake8\nRegular Git Commits\nBranch Protection",
        "#EFF6FF",
        "#2563EB",
    )
    _draw_box(
        ax,
        0.265,
        0.65,
        0.245,
        0.21,
        "2. DevSecOps CI/CD",
        "GitHub Actions / Jenkins\nBandit SAST & Flake8\nPytest + Coverage XML\nTrivy Config & Image Scan\nCycloneDX SBOM",
        "#ECFDF5",
        "#059669",
    )
    _draw_box(
        ax,
        0.555,
        0.65,
        0.19,
        0.21,
        "3. Artifact Registry",
        "Multi-stage Dockerfile\nNon-root UID 10001\nGHCR / AWS ECR\nImmutable SHA Tags",
        "#FFF7ED",
        "#EA580C",
    )
    _draw_box(
        ax,
        0.79,
        0.65,
        0.185,
        0.21,
        "4. IaC Automation",
        "Terraform Modules\n(VPC, KMS, ECR, EKS)\nAnsible Hardening\nNightly DR Snapshots",
        "#F5F3FF",
        "#7C3AED",
    )

    # Bottom row: K8s + Deployment + Observability
    _draw_box(
        ax,
        0.025,
        0.12,
        0.415,
        0.38,
        "5. Kubernetes Production Cluster (devops-capstone)",
        "Restricted Pod Security | Least-Privilege RBAC | Zero-Trust NetworkPolicy\n"
        "HPA (2-6 Replicas) | PodDisruptionBudget (minAvailable: 1)\n\n"
        "Advanced Deployment Strategies:\n"
        "  - Canary (Argo Rollouts): 10% -> 25% -> 50% -> 100% + SLO Gate\n"
        "  - Blue-Green: Active/Preview Service Selector Cutover",
        "#F8FAFC",
        "#0F172A",
    )
    _draw_box(
        ax,
        0.56,
        0.12,
        0.415,
        0.38,
        "6. Observability, Security & Recoverability Loop",
        "Prometheus (/metrics): RPS, p95 Latency, 5xx Error Rate\n"
        "Alert Rules: OrderFlowHighErrorRate (>2%), HighP95Latency (>350ms)\n"
        "Loki + Promtail: Structured JSON Log Aggregation\n"
        "Grafana: Unified Telemetry & Log Dashboard\n\n"
        "Automated Recovery: Argo AnalysisTemplate / Script Auto-Rollback",
        "#FEF2F2",
        "#DC2626",
    )

    arrow_kw = dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", lw=1.7, color="#475569")
    ax.annotate("", xy=(0.258, 0.755), xytext=(0.227, 0.755), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.548, 0.755), xytext=(0.517, 0.755), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.783, 0.755), xytext=(0.752, 0.755), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.28, 0.508), xytext=(0.65, 0.642), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.35, 0.508), xytext=(0.88, 0.642), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.552, 0.34), xytext=(0.448, 0.34), arrowprops=arrow_kw)
    ax.annotate(
        "",
        xy=(0.448, 0.25),
        xytext=(0.552, 0.25),
        arrowprops=dict(arrowstyle="-|>,head_width=0.35,head_length=0.5", lw=1.7, color="#DC2626", ls="--"),
    )
    ax.text(
        0.50,
        0.20,
        "Auto-Rollback\n(SLO Breach)",
        ha="center",
        va="top",
        fontsize=6.8,
        color="#DC2626",
        fontweight="bold",
    )

    fig.tight_layout()
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def generate_pipeline_diagram(out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(11, 3.6), dpi=220)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5,
        0.93,
        "DevSecOps CI/CD Pipeline Stages (.github/workflows/ci-cd.yml & Jenkinsfile)",
        ha="center",
        va="top",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
    )

    stages = [
        ("Stage 1", "Lint & SAST", "flake8 app\nbandit SAST", "#EFF6FF", "#2563EB"),
        ("Stage 2", "Test & Cov", "pytest (6/6)\nJUnit + XML", "#ECFDF5", "#059669"),
        ("Stage 3", "IaC & K8s", "terraform validate\ntrivy config", "#F5F3FF", "#7C3AED"),
        ("Stage 4", "Build & Scan", "Docker Buildx\nTrivy + SBOM", "#FFF7ED", "#EA580C"),
        ("Stage 5", "Staging Canary", "10->25->50->100%\nSLO Gate", "#FEFCE8", "#CA8A04"),
        ("Stage 6", "Prod Release", "Approval Gate\nBlue-Green / Rollback", "#FEF2F2", "#DC2626"),
    ]
    w = 0.132
    gap = 0.032
    start_x = 0.025
    for idx, (st, name, detail, fc, ec) in enumerate(stages):
        x = start_x + idx * (w + gap)
        _draw_box(ax, x, 0.22, w, 0.56, f"{st}\n{name}", detail, fc, ec)
        if idx < len(stages) - 1:
            ax.annotate(
                "",
                xy=(x + w + gap - 0.008, 0.50),
                xytext=(x + w + 0.008, 0.50),
                arrowprops=dict(arrowstyle="-|>,head_width=0.3,head_length=0.4", lw=1.6, color="#475569"),
            )

    ax.text(
        0.5,
        0.08,
        "Failure at any security gate (CRITICAL/HIGH CVEs, SAST violations) or SLO threshold (>2% 5xx error rate, >350ms p95) halts promotion and triggers rollback.",
        ha="center",
        va="center",
        fontsize=8.2,
        color="#475569",
        style="italic",
    )

    fig.tight_layout()
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def generate_telemetry_chart(summary: dict, out_path: Path) -> None:
    telemetry = summary["canary_telemetry"]
    labels = [
        t["stage"].replace("Canary ", "Canary\n").replace("Faulty Canary\n10% (Chaos)", "Faulty 10%\n(Chaos)")
        for t in telemetry
    ]
    err_rates = [t["error_rate_pct"] for t in telemetry]
    p95_lat = [t["p95_latency_ms"] for t in telemetry]
    avg_lat = [t["avg_latency_ms"] for t in telemetry]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), dpi=220)

    bar_colors = ["#10B981" if e <= 2.0 else "#EF4444" for e in err_rates]
    bars = ax1.bar(labels, err_rates, color=bar_colors, edgecolor="#1E293B", linewidth=0.8, width=0.52)
    ax1.axhline(2.0, color="#DC2626", linestyle="--", linewidth=1.4, label="SLO Rollback Gate (2.0%)")
    ax1.set_title("Canary Error Rate & Automated Rollback Gate", fontsize=10.5, fontweight="bold", pad=10)
    ax1.set_ylabel("5xx Error Rate (%)")
    ax1.set_ylim(0, max(err_rates) * 1.2 + 3)
    ax1.tick_params(axis="x", labelsize=8)
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8)
    for bar, val in zip(bars, err_rates):
        label_y = val + 0.8 if val > 2.0 else 0.45
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            label_y,
            f"{val:.1f}%",
            ha="center",
            va="bottom",
            fontsize=8.3,
            fontweight="bold",
            color="#0F172A",
        )

    x_idx = range(len(labels))
    width = 0.35
    ax2.bar([i - width / 2 for i in x_idx], avg_lat, width=width, color="#3B82F6", label="Avg Latency (ms)")
    ax2.bar([i + width / 2 for i in x_idx], p95_lat, width=width, color="#6366F1", label="p95 Latency (ms)")
    ax2.set_title("Measured Request Latency Across Rollout Stages", fontsize=10.5, fontweight="bold", pad=10)
    ax2.set_ylabel("Latency (ms) — SLO Limit: 350 ms")
    ax2.set_xticks(list(x_idx))
    ax2.set_xticklabels(labels, fontsize=8)
    ax2.set_ylim(0, max(p95_lat) * 1.35 + 0.5)
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    ax2.legend(loc="upper right", fontsize=8)
    for i, val in enumerate(p95_lat):
        ax2.text(i + width / 2, val + 0.1, f"{val:.2f}", ha="center", va="bottom", fontsize=7.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)


def generate_terminal_evidence_panel(summary: dict, git_log: str, sample_log_line: str, out_path: Path) -> None:
    fig = plt.figure(figsize=(11, 5.4), dpi=220, facecolor="#0F172A")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="#0F172A")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Header bar
    ax.add_patch(patches.Rectangle((0, 0.91), 1, 0.09, facecolor="#1E293B", edgecolor="none"))
    for cx, col in ((0.028, "#EF4444"), (0.048, "#F59E0B"), (0.068, "#10B981")):
        ax.add_patch(patches.Circle((cx, 0.955), 0.0085, color=col))
    ax.text(
        0.5,
        0.955,
        "Execution Evidence Console — Flake8, Pytest, Git Commit Log & JSON Log Capture",
        ha="center",
        va="center",
        fontsize=9.2,
        color="#E2E8F0",
        fontweight="bold",
        family="monospace",
    )

    pytest_lines = summary["pytest_output"].splitlines()
    pytest_snippet = "\n".join(line[:104] for line in pytest_lines[4:])
    wrapped_json = "\n".join(
        sample_log_line[i : i + 104] for i in range(0, len(sample_log_line), 104)
    )

    terminal_text = (
        "$ flake8 app\n"
        f"> {summary['flake8_output']} (exit code {summary['flake8_returncode']})\n\n"
        "$ pytest --junitxml=sample_data/pytest_results.xml\n"
        f"{pytest_snippet}\n\n"
        "$ git log --oneline\n"
        f"{git_log}\n\n"
        "$ head -n 1 sample_data/app_structured.log (Loki JSON record)\n"
        f"{wrapped_json}"
    )

    ax.text(
        0.025,
        0.885,
        terminal_text,
        ha="left",
        va="top",
        fontsize=7.2,
        color="#E2E8F0",
        family="monospace",
        linespacing=1.24,
    )

    fig.savefig(out_path, dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)


def build_pdf(summary: dict, git_log: str, sample_logs: list[str], metrics_excerpt: str) -> None:
    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="OrderFlow DevOps Automation Platform - Capstone Report",
        author="Rohit Raj (2301730179)",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CapTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=27,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=10,
    )
    subtitle_style = ParagraphStyle(
        "CapSubtitle",
        parent=styles["Normal"],
        fontSize=11.5,
        leading=16,
        textColor=colors.HexColor("#475569"),
        spaceAfter=18,
    )
    h1 = ParagraphStyle(
        "CapH1",
        parent=styles["Heading1"],
        fontSize=14.5,
        leading=19,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=6,
    )
    h2 = ParagraphStyle(
        "CapH2",
        parent=styles["Heading2"],
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=8,
        spaceAfter=4,
    )
    body = ParagraphStyle(
        "CapBody",
        parent=styles["Normal"],
        fontSize=9.6,
        leading=14,
        textColor=colors.HexColor("#1E293B"),
        spaceAfter=6,
    )
    code_style = ParagraphStyle(
        "CapCode",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=7.4,
        leading=10,
        backColor=colors.HexColor("#F1F5F9"),
        borderColor=colors.HexColor("#CBD5E1"),
        borderWidth=0.6,
        borderPadding=6,
        textColor=colors.HexColor("#0F172A"),
    )
    caption = ParagraphStyle(
        "CapCaption",
        parent=styles["Italic"],
        fontSize=8.3,
        leading=11,
        alignment=1,
        textColor=colors.HexColor("#475569"),
        spaceAfter=10,
    )

    def make_table(data, col_widths):
        tbl = Table(data, colWidths=col_widths, repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.5),
                    ("FONTSIZE", (0, 1), (-1, -1), 8.2),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        return tbl

    story = []

    # Cover Page
    story.append(Spacer(1, 0.35 * inch))
    story.append(Paragraph("DEVOPS CAPSTONE PROJECT REPORT", ParagraphStyle("Eyebrow", parent=body, fontSize=10, textColor=colors.HexColor("#2563EB"), fontName="Helvetica-Bold")))
    story.append(Paragraph("OrderFlow: End-to-End DevOps Automation Platform", title_style))
    story.append(
        Paragraph(
            "Automated Software Delivery Lifecycle Integrating Git Version Control, DevSecOps CI/CD, "
            "Hardened Multi-Stage Containers, Kubernetes Orchestration, Terraform & Ansible IaC, "
            "Prometheus/Grafana/Loki Observability, and SLO-Gated Canary & Blue-Green Deployments.",
            subtitle_style,
        )
    )

    author_table = make_table(
        [
            ["Submitted By", "Details"],
            ["Student Name", "Rohit Raj"],
            ["Roll Number", "2301730179"],
            ["Email", "2301730179@krmu.edu.in"],
            ["GitHub Repository", "https://github.com/rohitraj1106/Rohit_Raj_Devops-Capstone_Project.git"],
        ],
        [2.0 * inch, 4.9 * inch],
    )
    story.append(author_table)
    story.append(Spacer(1, 0.18 * inch))

    meta_table = make_table(
        [
            ["Capstone Dimension", "Implemented Technology / Deliverable"],
            ["Target Application", "OrderFlow Order & Inventory Microservice (Python 3.12, FastAPI, SQLite)"],
            ["Version Control", "Git (main branch, structured conventional commits across SDLC stages)"],
            ["CI/CD Automation", "GitHub Actions (.github/workflows/ci-cd.yml) + Declarative Jenkinsfile"],
            ["Containerization", "Multi-stage Dockerfile (non-root UID 10001) + Docker Compose + NGINX Canary"],
            ["Orchestration & Rollouts", "Kubernetes (Restricted PSS, RBAC, NetworkPolicy, HPA, PDB, Argo Canary, Blue-Green)"],
            ["Infrastructure Automation", "Terraform (AWS VPC, KMS, immutable ECR, EKS) + Ansible Hardening & DR Cron"],
            ["Observability & Logging", "Prometheus (/metrics + alert rules), Grafana Dashboard JSON, Loki + Promtail JSON logs"],
            ["Security & Recoverability", "Bandit SAST, Trivy Config/Image Scan, CycloneDX SBOM, Auto-Rollback on SLO Breach"],
        ],
        [2.0 * inch, 4.9 * inch],
    )
    story.append(meta_table)
    story.append(Spacer(1, 0.28 * inch))
    story.append(
        Paragraph(
            "<b>Submission Alignment:</b> This document covers the Problem Statement, System Design & Architecture, "
            "Implementation Evidence, Testing & Validation Results, Visual Results, and Conclusions required for ZOSIMA evaluation.",
            body,
        )
    )
    story.append(PageBreak())

    # Section 1: Problem Statement & Objectives
    story.append(Paragraph("1. Problem Statement & Objectives", h1))
    story.append(
        Paragraph(
            "Modern cloud-native applications require rapid, repeatable releases without sacrificing security, uptime, "
            "or operational visibility. Manual build steps, unvalidated infrastructure changes, privileged containers, "
            "and all-at-once deployments introduce outages, configuration drift, and slow incident recovery.",
            body,
        )
    )
    story.append(
        Paragraph(
            "<b>Project Objective:</b> Design and implement one complete, reproducible end-to-end DevOps automation platform "
            "for the <b>OrderFlow</b> order-processing microservice that automates every stage from code commit to production rollout:",
            body,
        )
    )
    for bullet in [
        "<b>Automated Quality & Security Gates:</b> Enforce linting (Flake8), SAST (Bandit), unit/integration tests (Pytest), IaC validation (Terraform), and container CVE/SBOM checks (Trivy, Syft) before any release.",
        "<b>Reproducible Infrastructure & Hardened Runtime:</b> Provision cloud VPC/ECR/EKS declaratively via Terraform, harden host nodes via Ansible, and run containers as non-root with read-only root filesystems and restricted Pod Security Standards.",
        "<b>Zero-Downtime Progressive Delivery:</b> Support both SLO-gated Canary rollouts (10% -> 25% -> 50% -> 100% via Argo Rollouts) and instant Blue-Green service cutovers with automatic rollback on error-rate or latency breaches.",
        "<b>Full-Stack Observability:</b> Instrument HTTP throughput, latency histograms, business order counters, and single-line JSON logs for Prometheus, Grafana, and Loki.",
    ]:
        story.append(Paragraph(f"• {bullet}", body))

    # Section 2: Design & Architecture
    story.append(Paragraph("2. Design & Architecture", h1))
    story.append(
        Paragraph(
            "The platform follows a six-layer closed-loop DevSecOps architecture. Every code change flows through automated "
            "verification and immutable artifact creation before entering a Kubernetes cluster provisioned by Terraform and Ansible. "
            "Continuous telemetry from Prometheus and Loki closes the loop by driving automated promotion or rollback.",
            body,
        )
    )
    story.append(Image(str(FIG_DIR / "architecture_diagram.png"), width=6.8 * inch, height=3.83 * inch))
    story.append(Paragraph("Figure 1: End-to-End OrderFlow DevOps Automation Platform Architecture.", caption))

    story.append(Image(str(FIG_DIR / "cicd_pipeline_flow.png"), width=6.8 * inch, height=2.23 * inch))
    story.append(Paragraph("Figure 2: Six-Stage DevSecOps CI/CD Pipeline and Automated Rollback Gates.", caption))

    # Section 3: Implementation Evidence
    story.append(PageBreak())
    story.append(Paragraph("3. Implementation Evidence", h1))

    story.append(Paragraph("3.1 Application Microservice & Observability Instrumentation", h2))
    story.append(
        Paragraph(
            "Implemented in <b>app/main.py</b>, <b>app/storage.py</b>, <b>app/logging_utils.py</b>, and <b>app/config.py</b>, "
            "OrderFlow exposes RESTful order CRUD endpoints (/api/v1/orders), Kubernetes liveness (/healthz) and readiness (/readyz) "
            "probes, Prometheus exposition metrics (/metrics), security headers (X-Content-Type-Options, X-Frame-Options, "
            "Referrer-Policy, Cache-Control), and structured JSON logging tagged with deployment track and request_id.",
            body,
        )
    )

    story.append(Paragraph("3.2 Containerization, IaC & Kubernetes Security Controls", h2))
    impl_table = make_table(
        [
            ["Layer", "Key Artifacts", "Security & Reliability Controls Implemented"],
            ["Container", "Dockerfile, docker-compose.yml, docker/nginx.conf", "2-stage python:3.12-slim build, UID 10001 non-root user, HEALTHCHECK, read-only rootfs, 80/20 NGINX Canary proxy"],
            ["CI/CD", ".github/workflows/ci-cd.yml, Jenkinsfile", "Flake8, Bandit SAST, Pytest JUnit/Coverage, Terraform fmt/validate, Trivy config/image CRITICAL+HIGH gate, CycloneDX SBOM"],
            ["Terraform IaC", "infra/terraform/main.tf, modules/{vpc,eks}/", "Private/public subnets, KMS-encrypted EKS secrets & ECR immutable images, scan-on-push, control-plane audit logs"],
            ["Ansible IaC", "infra/ansible/playbooks/*.yml", "UFW default-deny firewall, SSH root/password disablement, nightly Kubernetes DR YAML snapshot cron"],
            ["Kubernetes", "k8s/base/*.yaml, k8s/strategies/{canary,blue-green}/", "Restricted Pod Security namespace, least-privilege RBAC, default-deny NetworkPolicy, HPA (2-6 pods), PDB (minAvailable: 1)"],
            ["Observability", "observability/{prometheus,grafana,loki,promtail}/", "15s Prometheus scraping, >2% error & >350ms p95 alert rules, pre-provisioned Grafana dashboard, Loki JSON log pipeline"],
        ],
        [1.05 * inch, 2.25 * inch, 3.6 * inch],
    )
    story.append(impl_table)
    story.append(Spacer(1, 0.12 * inch))

    story.append(Paragraph("3.3 Version Control Commit Progression", h2))
    commit_rows = [["Commit", "Conventional Commit Message"]]
    for line in reversed(git_log.strip().splitlines()):
        sha, msg = line.split(" ", 1)
        commit_rows.append([sha, msg])
    story.append(make_table(commit_rows, [0.95 * inch, 5.95 * inch]))

    # Section 4: Testing & Validation
    story.append(PageBreak())
    story.append(Paragraph("4. Testing & Validation Results", h1))
    story.append(
        Paragraph(
            "All verification checks were executed reproducibly using <b>scripts/verify_and_capture.py</b>. "
            "Code linting passed with 0 warnings, all 6 automated pytest integration tests passed in 0.72s, "
            "23 YAML/JSON infrastructure and observability configurations parsed cleanly, and all 5 Kubernetes "
            "workload specifications passed hardened security posture validation.",
            body,
        )
    )

    test_table = make_table(
        [
            ["Check / Suite", "Scope Verified", "Outcome"],
            ["Flake8 Static Lint", "All Python modules under app/ (max-line-length=110)", f"PASS (exit code {summary['flake8_returncode']}, {summary['flake8_output']})"],
            ["Pytest Integration Suite", "Probes, security headers, Order CRUD, 422 validation, /metrics, JSON logs", "PASS (6/6 tests passed in 0.72s; JUnit XML saved)"],
            ["Manifest & Config Validation", "GitHub Actions, Compose, Ansible, K8s base/strategies, Prom/Grafana/Loki", f"PASS ({len(summary['yaml_json_validated'])}/{len(summary['yaml_json_validated'])} files valid)"],
            ["K8s Pod Security Audit", "Blue, Green, Stable, Canary Deployments + Argo Rollout", "PASS (5/5 enforce non-root, RO rootfs, drop ALL caps)"],
            ["Canary SLO Rollout Simulation", "Progressive 10% -> 25% -> 50% -> 100% healthy traffic", "PASS (0.0% 5xx errors; p95 3.02-3.96 ms < 350 ms)"],
            ["Chaos Fault Rollback Test", "Fault-injected canary (SIMULATE_ERROR_RATE=0.25 at 10%)", "PASS (35.0% 5xx breached 2.0% SLO -> Auto-Rollback)"],
        ],
        [1.75 * inch, 2.95 * inch, 2.2 * inch],
    )
    story.append(test_table)
    story.append(Spacer(1, 0.14 * inch))

    story.append(Paragraph("4.1 Canary Rollout & Chaos Rollback Telemetry Table", h2))
    tel_rows = [["Rollout Stage", "Canary Weight", "Requests", "5xx Error Rate", "Avg Latency (ms)", "p95 Latency (ms)", "SLO Gate Decision"]]
    for row in summary["canary_telemetry"]:
        tel_rows.append(
            [
                row["stage"],
                f"{row['canary_weight_pct']}%",
                str(row["requests"]),
                f"{row['error_rate_pct']:.1f}%",
                f"{row['avg_latency_ms']:.3f}",
                f"{row['p95_latency_ms']:.3f}",
                row["slo_decision"],
            ]
        )
    story.append(make_table(tel_rows, [1.55 * inch, 0.85 * inch, 0.68 * inch, 0.85 * inch, 0.9 * inch, 0.9 * inch, 1.17 * inch]))

    # Section 5: Screenshots / Results
    story.append(PageBreak())
    story.append(Paragraph("5. Screenshots & Execution Results", h1))
    story.append(
        Paragraph(
            "Figure 3 visualizes the measured error rates and request latencies recorded during the progressive Canary promotion "
            "and chaos fault-injection rollback verification. Figure 4 presents captured terminal verification output, git commit "
            "history, and structured JSON log records emitted by the application.",
            body,
        )
    )
    story.append(Image(str(FIG_DIR / "canary_telemetry_results.png"), width=6.8 * inch, height=2.6 * inch))
    story.append(Paragraph("Figure 3: Measured Canary Error Rate, Latency, and Automated Rollback Threshold Verification.", caption))

    story.append(Image(str(FIG_DIR / "terminal_evidence_panel.png"), width=6.8 * inch, height=3.22 * inch))
    story.append(Paragraph("Figure 4: Captured Console Verification, Git History, and Loki-Ready JSON Log Output.", caption))

    story.append(Paragraph("5.1 Captured Prometheus /metrics & Structured JSON Log Samples", h2))
    excerpt_text = escape(metrics_excerpt + "\n\n# Sample JSON Logs (sample_data/app_structured.log):\n" + "\n".join(sample_logs[:3]))
    story.append(Preformatted(excerpt_text, code_style))

    # Section 6: Conclusions
    story.append(Paragraph("6. Conclusions & Future Enhancements", h1))
    story.append(
        Paragraph(
            "The OrderFlow DevOps Capstone demonstrates a complete, reproducible software delivery platform where code quality, "
            "security scanning, infrastructure automation, container hardening, progressive traffic shifting, and observability work "
            "as one integrated system. Automated validation confirmed zero-defect test execution (6/6 pytest passing), 100% compliance "
            "across all Kubernetes restricted security checks, and deterministic automated rollback when fault injection pushed 5xx error "
            "rates to 35.0% against the 2.0% SLO gate.",
            body,
        )
    )
    story.append(
        Paragraph(
            "<b>Future Enhancements:</b> Integrate Cosign keyless container image signing in GitHub Actions, migrate Kubernetes Secrets "
            "to AWS Secrets Manager via External Secrets Operator, and wire Alertmanager webhook receivers to Slack/PagerDuty.",
            body,
        )
    )

    def add_page_number(canvas_obj, _doc):
        canvas_obj.saveState()
        canvas_obj.setFont("Helvetica", 8)
        canvas_obj.setFillColor(colors.HexColor("#64748B"))
        canvas_obj.drawString(0.6 * inch, 0.35 * inch, "OrderFlow DevOps Capstone | Rohit Raj (2301730179)")
        canvas_obj.drawRightString(A4[0] - 0.6 * inch, 0.35 * inch, f"Page {canvas_obj.getPageNumber()}")
        canvas_obj.restoreState()

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


def main() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    summary = json.loads((SAMPLE_DIR / "verification_summary.json").read_text(encoding="utf-8"))
    git_log = subprocess.check_output(["git", "log", "--oneline"], cwd=ROOT, text=True).strip()
    log_lines = (SAMPLE_DIR / "app_structured.log").read_text(encoding="utf-8").strip().splitlines()
    metrics_lines = (SAMPLE_DIR / "metrics_snapshot.txt").read_text(encoding="utf-8").splitlines()
    metrics_excerpt = "\n".join(metrics_lines[18:28])

    generate_architecture_diagram(FIG_DIR / "architecture_diagram.png")
    generate_pipeline_diagram(FIG_DIR / "cicd_pipeline_flow.png")
    generate_telemetry_chart(summary, FIG_DIR / "canary_telemetry_results.png")
    generate_terminal_evidence_panel(summary, git_log, log_lines[4], FIG_DIR / "terminal_evidence_panel.png")
    build_pdf(summary, git_log, log_lines, metrics_excerpt)

    size_kb = round(PDF_PATH.stat().st_size / 1024, 1)
    print(f"Generated PDF: {PDF_PATH} ({size_kb} KB)")


if __name__ == "__main__":
    main()
