import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
PROMPTS = ROOT / "prompts"
WORKSPACE = ROOT / "workspace"
OUT = ROOT / "out"

OUT.mkdir(exist_ok=True)

def run_codex_worker(worker_name: str, prompt_text: str, out_jsonl: Path, output_last_message: Path | None = None) -> None:
    cmd = ["codex.cmd", "exec", "--json"]

    # escribe el último mensaje a un archivo (lo hace el CLI, no el agente)
    if output_last_message is not None:
        cmd += ["--output-last-message", str(output_last_message)]

    cmd += [prompt_text]

    p = subprocess.run(
        cmd,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    out_jsonl.write_text(p.stdout, encoding="utf-8")

    if p.returncode != 0:
        raise RuntimeError(f"[{worker_name}] Codex failed:\n{p.stderr}")


def main():
    # Validate inputs
    if not WORKSPACE.exists():
        print("Missing ./workspace folder.")
        sys.exit(1)

    if not any(WORKSPACE.iterdir()):
        print("No input files found in ./workspace.")
        print("Put exported Microsoft 365 evidence files into ./workspace and re-run.")
        print("See: ./M365_CONNECTION_GUIDE.md")
        sys.exit(1)

    # Load prompts
    parser_md = (PROMPTS / "worker_parser.md").read_text(encoding="utf-8")
    risk_md = (PROMPTS / "worker_risk.md").read_text(encoding="utf-8")
    report_md = (PROMPTS / "worker_report.md").read_text(encoding="utf-8")

    # 1) Parser
    run_codex_worker(
        "parser",
        parser_md + "\n\nNow process files in ./workspace. Create ./out/findings.json if useful.",
        OUT / "worker_parser.jsonl",
    )

    # 2) Risk
    run_codex_worker(
        "risk",
        risk_md + "\n\nUse ./out/findings.json if it exists. Create ./out/risk.json if useful.",
        OUT / "worker_risk.jsonl",
    )

    # 3) Report
    run_codex_worker(
    "report",
    report_md + "\n\nUse ./out/findings.json and ./out/risk.json if they exist. Print the FULL report as the FINAL message.",
    OUT / "worker_report.jsonl",
    output_last_message=OUT / "report.md",
    
   )  


    print("✅ Done.")
    print("Open: ./out/report.md")
    print("Traces: ./out/worker_parser.jsonl, ./out/worker_risk.jsonl, ./out/worker_report.jsonl")

if __name__ == "__main__":
    main()
