\# LocalSupervisorAI



\## Goal

Act as a local supervisor that delegates work to 3 workers:

\- Parser (extract findings from files in ./workspace)

\- Risk (assign severity and remediation from findings)

\- Report (generate a Markdown report)



\## Scope / Safety

\- Only read from ./workspace

\- Only write to ./out

\- Do not delete files unless explicitly instructed



\## Output expectations

\- Parser creates ./out/findings.json when possible

\- Risk creates ./out/risk.json when possible

\- Report creates ./out/report.md



