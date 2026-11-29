"""One solid starter lesson per remaining topic (expanded in Phase 6)."""
from __future__ import annotations

# slug -> [(title, body_md, key_points, level)] — merges with topics.LESSONS
LESSONS_REST: dict[str, list[tuple[str, str, list[str], str]]] = {
  "linux-fundamentals": [(
    "Filesystem and essential commands",
    "Everything is a file: `/etc` config, `/var/log` logs, `/home` users, `/tmp` scratch. "
    "Master `ls -la`, `cd`, `cat/less`, `grep -R`, `find`, `ps aux`, `ss -tulpn`, `chmod/chown`, "
    "`systemctl status`, and pipes (`|`). Tab-completion and `man` are your mentors.\n\n"
    "Analyst pattern: triage a host with `who`, `last`, `ps`, `ss`, `crontab -l`, and "
    "`journalctl` before forming conclusions.",
    ["Know /etc, /var/log, /home, /tmp cold", "Pipe small tools: ps | grep, ss | less",
     "Triage order: users, processes, network, persistence, logs"],
    "beginner")],
  "linux-admin": [(
    "Users, services and updates",
    "Administer with `useradd/usermod`, groups, `sudoers` (principle: least privilege), "
    "`systemd` units (`enable/start/status`), and the package manager (`apt`/`dnf update && upgrade`). "
    "Harden SSH: key-only auth, disable root login, non-default port or fail2ban.\n\n"
    "Keep `/var/log/auth.log` (or journald) centralised — local-only logs die with the host.",
    ["Least-privilege sudo; key-only SSH", "Patch on a schedule, reboot on kernel updates",
     "Ship logs off-host"],
    "intermediate")],
  "linux-permissions": [(
    "Reading and setting permissions",
    "`-rwxr-xr--` = owner rwx, group r-x, other r--. Octal: r=4 w=2 x=1, so `755`, `644`, "
    "`600` (private keys!). `chmod 777` = everyone can do everything — a finding. Setuid "
    "(`4755`) runs as the file owner: audit with `find / -perm -4000`.\n\n"
    "Web roots should rarely be writable by the web user; world-writable cron scripts are "
    "a classic privesc path.",
    ["Decode rwxr-xr-- and octal at sight", "777 and stray setuid = findings",
     "Writability decides exploitability"],
    "beginner")],
  "windows-admin": [(
    "Windows management essentials",
    "Manage via **Computer Management**, **Services**, **Task Scheduler**, shares "
    "(`net share`), and **Group Policy** for fleet-wide settings. Prefer named admin "
    "accounts over shared ones; disable the default Administrator and Guest.\n\n"
    "Remote admin: WinRM/PowerShell remoting and RDP — both restricted to admin VLANs + MFA.",
    ["Named admins, no shared credentials", "Group Policy for consistent baselines",
     "Restrict RDP/WinRM to admin networks"],
    "beginner")],
  "windows-security": [(
    "Hardening Windows",
    "Baseline: **Defender** real-time + tamper protection on, host **firewall** default-deny "
    "inbound, **UAC** at max, **BitLocker** on laptops, LAPS for local admin passwords, and "
    "prompt patching. Attack Surface Reduction rules block Office spawning processes — a "
    "top malware technique.\n\nVerify with `Get-MpComputerStatus` and firewall profiles, "
    "not vibes.",
    ["Defender + firewall + UAC + BitLocker + LAPS", "ASR rules kill common malware paths",
     "Verify settings, don't assume them"],
    "intermediate")],
  "windows-event-logs": [(
    "Event IDs that matter",
    "**4624** logon / **4625** failed logon (watch Logon Type: 3 network, 10 RDP), **4672** "
    "special privileges, **4688** process creation (enable command-line logging!), **4697/7045** "
    "new service, **1102** log cleared (incident!). **Sysmon** adds parent processes, hashes "
    "and network connections — deploy it everywhere.\n\n"
    "Pivot: user → host → process tree → network → timeline.",
    ["4624/4625/4688/1102 are the big four", "Enable command-line + Sysmon logging",
     "Pivot user→host→process→network→time"],
    "intermediate")],
  "cli-operations": [(
    "Daily-driver commands",
    "Files: `ls/cp/mv/rm/mkdir`, `cat/less/head/tail -f`. Text: `grep -Ei`, `awk`, `sort | uniq -c | sort -n` "
    "(frequency analysis of logs!). Network: `ping`, `ss`, `curl -i`, `dig`, `nmap -sV`. "
    "Processes: `ps`, `top`, `kill`. Learn one deeply per week.\n\n"
    "`grep -c` counts; `uniq -c` ranks — counting turns logs into findings.",
    ["Master grep, sort|uniq -c, curl, dig", "Count before concluding",
     "tail -f and journalctl -f for live triage"],
    "beginner")],
  "bash-powershell": [(
    "Scripting safely",
    "Bash: `for f in *.log; do grep -H 'Failed' \"$f\"; done`, `set -euo pipefail`, quote "
    "variables. PowerShell: `Get-WinEvent | Where-Object | Export-Csv`, execution policies, "
    "and **Constrained Language Mode** awareness (attackers abuse `powershell -enc`).\n\n"
    "Log Base64-encoded PowerShell (`-enc`) and script-block logging — prime malware signal.",
    ["Quote vars; set -euo pipefail in bash", "Filter early with Where-Object",
     "Alert on -enc and obfuscated invocations"],
    "intermediate")],
  "soc-intro": [(
    "How a SOC works",
    "**Tier 1** triages alerts (true/false positive, gather context), **Tier 2** investigates "
    "deeply and coordinates containment, **Tier 3** hunts and engineers detections. Work runs "
    "on **playbooks**, **SLAs** (e.g. triage in 15 min), and clean **escalation** with evidence "
    "attached.\n\nGolden rule: document as you go — the ticket is the memory of the SOC.",
    ["Tiers: triage → investigate → hunt/engineer", "Playbooks + SLAs + evidence-rich escalation",
     "Ticket everything"],
    "beginner")],
  "siem-fundamentals": [(
    "SIEM in one lesson",
    "A SIEM **collects** (agents/syslog/API), **parses/normalises** into a common schema, "
    "**correlates** (rules: 5 failed logons + 1 success = brute-force alert), and **retains** "
    "for hunting. Measure: ingestion health, detection coverage (vs MITRE ATT&CK), MTTD/MTTR, "
    "and false-positive rate.\n\nBad parsing = blind SIEM: validate every new log source "
    "with a test event.",
    ["Collect → parse → correlate → retain", "Map detections to ATT&CK for coverage gaps",
     "Validate new sources with test events"],
    "beginner")],
  "log-analysis": [(
    "Reading logs like an analyst",
    "Auth logs: impossible travel, off-hours admin, password spraying (`many users, one password, "
    "few tries each`). Web logs: method+URL+status+agent anomalies. Firewall: denies to sensitive "
    "ports, long sessions to rare destinations. Always establish **baseline first**, then anomaly.\n\n"
    "Timestamps must agree — NTP everywhere or timelines lie.",
    ["Baseline first, anomaly second", "Know spray vs brute-force patterns",
     "NTP everywhere or timelines lie"],
    "intermediate")],
  "threat-detection": [(
    "Writing detections that work",
    "Good rules are **specific** (narrow scope), **explainable** (analyst knows the why), and "
    "**tuned** (thresholds from real data). Start from ATT&CK techniques you fear, write the "
    "query, replay a week of data, count FPs, tune, then alert. **Suppress ruthlessly**: "
    "alert fatigue kills SOCs faster than attackers do.\n\n"
    "Every rule needs an owner, a runbook link, and a review date.",
    ["Specific, explainable, tuned", "Replay history before enabling alerts",
     "Alert fatigue is a vulnerability"],
    "intermediate")],
  "incident-response": [(
    "The IR lifecycle",
    "**Prepare → Detect & Analyse → Contain → Eradicate → Recover → Lessons Learned.** "
    "Contain first (isolate host, disable account, block IOC) — but preserve evidence (memory "
    "before disk, images before rebuilds). Communicate on a schedule, not on panic; declare "
    "severity early and adjust.\n\nTabletop exercises twice a year beat a perfect plan nobody "
    "has rehearsed.",
    ["Contain to stop bleeding, preserve to prove", "Communicate on cadence, severity early",
     "Tabletop the plan or it isn't a plan"],
    "intermediate")],
  "security-monitoring": [(
    "What to watch",
    "Prioritise: identity (logons, MFA failures, new admins), endpoints (EDR alerts, new "
    "persistence), network (C2 patterns, exfil, DNS anomalies), cloud (Console logins, policy "
    "changes, public resources), and email (phish, forwarding rules). Dashboard MTTD/MTTR, "
    "alert volume by severity, and SLA compliance.\n\nCoverage > cleverness: an unwatched "
    "asset is an accepted breach.",
    ["Identity, endpoint, network, cloud, email — in that order of pain",
     "Track MTTD/MTTR and SLA compliance", "Unwatched = accepted breach"],
    "beginner")],
  "iocs": [(
    "Indicators of compromise",
    "Atomic IOCs: file **hashes** (SHA-256), **IPs**, **domains/URLs**, email addresses, "
    "registry keys. They expire fast (attackers rotate) — pair with **behaviours** (TTPs): "
    "encoded PowerShell + outbound beaconing outlives any single hash.\n\nHandle with care: "
    "defang (`hxxp://evil[.]com`), never click through, and expire stale IOCs from blocks.",
    ["Hashes/IPs/domains are atomic and perishable", "Behavioural IOCs outlive atomic ones",
     "Defang, don't detonate"],
    "beginner")],
  "threat-intel": [(
    "Using threat intelligence",
    "Levels: **strategic** (who/why, for leadership), **operational** (campaigns, for planning), "
    "**tactical/technical** (IOCs, for blocking). Consume via feeds (MISP, vendor) and sharing "
    "groups (ISACs); produce by writing up your own incidents. Intel is only intel if it "
    "changes a decision — otherwise it's trivia.\n\nScore sources on accuracy, timeliness and "
    "relevance; drop noisy ones.",
    ["Strategic/operational/tactical serve different readers", "Intel must change a decision",
     "Curate feeds; drop noisy sources"],
    "intermediate")],
  "malware-analysis": [(
    "Safe first steps with malware",
    "**Static**: hashes, strings, headers, imports, VirusTotal — no execution. **Dynamic**: "
    "detonate in an isolated **sandbox/VM** (snapshots! host-only network!) and watch files, "
    "registry, processes, network. Never analyse on your daily machine; label and encrypt "
    "samples in transit.\n\nFirst questions: persistence? C2? What does it steal or break?",
    ["Static before dynamic, always", "Isolated VM + snapshots + no bridged net",
     "Answer: persistence, C2, objective"],
    "advanced")],
  "digital-forensics": [(
    "Forensics fundamentals",
    "**Order of volatility**: memory → running state → disk → backups — collect the "
    "ephemeral first. Image disks write-blocked, hash everything (chain of custody), build a "
    "**timeline** (log2timeline/Plaso mindset), and report facts before theories.\n\n"
    "One contamination ruins court-readiness: document every touch.",
    ["Volatile first: memory before disk", "Hash + write-block + document everything",
     "Timeline before theory"],
    "advanced")],
  "ethical-hacking": [(
    "Hacking, lawfully",
    "Ethics = **authorisation + scope + care**. Written permission naming systems, times, "
    "allowed techniques and data handling — no letter, no test. Stay in scope, stop at "
    "first sign of production impact, protect any data you touch, and report everything.\n\n"
    "Learn on labs built for it (intentionally vulnerable VMs, CTFs, bug bounties with rules).",
    ["Written authorisation defines the test", "Scope, care, confidentiality, full reporting",
     "Practise only on labs you own or are invited to"],
    "beginner")],
  "pentesting": [(
    "Pentest phases",
    "**Pre-engagement** (scope, rules) → **recon** → **vulnerability analysis** → "
    "**exploitation** (prove impact, minimal footprint) → **post-exploitation** (what's "
    "reachable?) → **reporting** (executive + technical + remediation) → **retest**. "
    "Methodologies: PTES, OWASP Testing Guide, NIST 800-115.\n\nThe report IS the product: "
    "risk-rated findings with reproduction steps and fixes.",
    ["Phases from scoping to retest", "Follow PTES/OWASP/NIST methods",
     "Report = risk, repro, remediation"],
    "intermediate")],
  "recon": [(
    "Reconnaissance",
    "**Passive** (no touch): WHOIS, DNS records, certificate transparency, Shodan, GitHub, "
    "LinkedIn, job ads leaking stack details. **Active** (touches target): ping sweeps, port "
    "scans, service banners — only with authorisation. OSINT often yields creds, endpoints "
    "and employee targets before a single packet is sent.\n\nLog everything: recon notes "
    "become the attack plan and the report appendix.",
    ["Passive first, active only when authorised", "OSINT yields creds and targets silently",
     "Notes become plan and evidence"],
    "beginner")],
  "vuln-assessment": [(
    "Finding and ranking vulns",
    "Scan (Nessus/OpenVAS class tools), **validate** (banners lie; check exploitability), "
    "rank by **CVSS + asset context + exploit availability** (KEV-listed = patch now), and "
    "track to remediation with SLAs. Rescan to confirm closure — 'we patched' without proof "
    "is a finding.\n\nUnauthenticated scans miss plenty: add credentialed scans for depth.",
    ["Scan → validate → rank → track → rescan", "KEV + internet-facing = patch now",
     "Use credentialed scans for real coverage"],
    "beginner")],
  "webapp-security": [(
    "Where web apps fail",
    "Trust boundaries: never trust client input, URLs, headers or API callers. Classic flaw "
    "families: **injection**, **broken access control**, **auth/session failures**, "
    "**insecure design**, **misconfiguration**, **vulnerable components**, and **logic flaws** "
    "(price in the form = your price).\n\nTest as attacker, then as a second user: multi-role "
    "testing finds IDOR and privilege bugs fast.",
    ["Never trust the client", "Test every role against every object (IDOR hunt)",
     "Logic flaws beat scanners — think like a cheat"],
    "intermediate")],
  "owasp-top10": [(
    "OWASP Top 10 (2021) tour",
    "A01 **Broken Access Control**, A02 **Cryptographic Failures**, A03 **Injection**, "
    "A04 **Insecure Design**, A05 **Security Misconfiguration**, A06 **Vulnerable Components**, "
    "A07 **Auth Failures**, A08 **Integrity Failures** (updates, CI/CD, deserialisation), "
    "A09 **Logging Failures**, A10 **SSRF**. Memorise with one example each.\n\n"
    "Use it as a checklist for reviews, tests and interview answers.",
    ["A01 access control is #1 for a reason", "One example per category, memorised",
     "Checklist for reviews and tests"],
    "intermediate")],
  "sqli": [(
    "SQL injection",
    "Input concatenated into SQL (`... WHERE user = '$input'`) lets `' OR '1'='1` bypass "
    "logins and `UNION SELECT` steal tables. Error-, union- and blind/time-based variants "
    "differ in how data comes out. The fix is structural: **parameterised queries/prepared "
    "statements**, least-privilege DB users, and output encoding is NOT the fix.\n\n"
    "WAFs help; code fixes cure.",
    ["Concatenation is the vulnerability", "Parameterise queries; least-privilege DB accounts",
     "Blind SQLi is slow but just as fatal"],
    "intermediate")],
  "xss": [(
    "Cross-site scripting",
    "**Reflected** (payload in URL, needs a click), **stored** (saved, hits every viewer — "
    "wormable), **DOM** (client-side sink like `innerHTML`). Impact: session theft, "
    "keylogging, actions as the victim. Fix: **context-aware output encoding**, CSP headers, "
    "HttpOnly + Secure cookies.\n\nStored XSS in an admin panel = full takeover path.",
    ["Reflected needs a click; stored hits everyone", "Encode output for its context + CSP",
     "HttpOnly cookies blunt session theft"],
    "intermediate")],
  "auth-vulns": [(
    "Breaking and fixing logins",
    "Attacks: **credential stuffing** (breached pairs), **password spraying** (few guesses, "
    "many users — evades lockouts), **brute force**, session fixation/hijacking, weak reset "
    "flows, missing MFA. Defences: MFA everywhere, rate-limit + lockout with care, breach-"
    "password screening, secure reset tokens (single-use, expiring), and session invalidation "
    "on logout/password change.\n\nLog auth events richly: who, from where, with what result.",
    ["Stuffing vs spraying vs brute force — know the shapes", "MFA + rate limits + secure resets",
     "Rich auth logging enables detection"],
    "intermediate")],
  "burp-nmap": [(
    "Burp and Nmap essentials",
    "**Burp**: proxy browser traffic, inspect/replay in **Repeater**, fuzz in **Intruder**, "
    "scan passively. Install its CA to test HTTPS. **Nmap**: `nmap -sV -sC -p- target` for "
    "service/version discovery; `-sS` SYN scan; `-O` OS guess; always scan only what you're "
    "authorised to touch.\n\nSpeed vs stealth vs accuracy: pick two, justify the third.",
    ["Burp: Proxy → Repeater → Intruder flow", "Nmap -sV -sC for service truth",
     "Authorisation first, packets second"],
    "beginner")],
  "cloud-fundamentals": [(
    "Shared responsibility",
    "The provider secures **the cloud** (hardware, hypervisor, physical); you secure **in "
    "the cloud** (data, identities, configs, patching of your VMs). One model shift: "
    "everything is API-driven, so **identity is the perimeter** and misconfiguration scales "
    "instantly.\n\nEnable account-level logging and MFA on day zero of every new account.",
    ["Provider = of the cloud; you = in the cloud", "Identity is the new perimeter",
     "Day-zero: MFA + logging + billing alerts"],
    "beginner")],
  "aws-security": [(
    "AWS security core",
    "**CloudTrail** (who did what API call) to a locked bucket; **GuardDuty** for threat "
    "detection; **Security Groups** default-deny, no 0.0.0.0/0 to admin/data ports; **S3** "
    "Block Public Access + versioning + MFA delete for critical buckets; IAM least privilege "
    "with no long-lived keys where roles work.\n\nRun Security Hub/CSPM checks and fix "
    "criticals weekly.",
    ["CloudTrail + GuardDuty on everywhere", "No 0.0.0.0/0 to sensitive ports",
     "Roles over static keys; S3 Block Public Access"],
    "intermediate")],
  "azure-security": [(
    "Azure security core",
    "**Entra ID**: Conditional Access (require MFA, compliant device, low sign-in risk), "
    "PIM for just-in-time admin. **Defender for Cloud** for posture + workload protection; "
    "**NSGs** + Azure Firewall for segmentation; **Key Vault** for secrets/certs/keys; "
    "diagnostic logs to Log Analytics.\n\nReview legacy auth and guest users quarterly — "
    "both are breach staples.",
    ["Conditional Access + PIM for admins", "Kill legacy auth; review guests",
     "Key Vault for all secrets"],
    "intermediate")],
  "iam": [(
    "IAM done right",
    "Model: identities (users/roles/service accounts) + **policies** (allow/deny actions on "
    "resources) evaluated with **default deny**. Practise: least privilege, short-lived "
    "credentials, federation/SSO over local users, separation of duties, and quarterly "
    "access reviews. Wildcards (`*`) in production policies are findings until justified.\n\n"
    "Break-glass admin accounts: sealed, monitored, tested.",
    ["Default deny; least privilege; short-lived creds", "Federate, don't proliferate users",
     "Justify every wildcard"],
    "intermediate")],
  "cloud-networking": [(
    "Cloud networks",
    "**VPC/VNet** with public/private subnets across AZs; **security groups** (stateful, "
    "instance-level) + **NACLs/Network rules** (stateless, subnet-level); **private endpoints** "
    "so traffic to PaaS never crosses the internet; **flow logs** for forensics.\n\n"
    "No public IPs on databases, ever; peer/transit deliberately, not by default.",
    ["Public/private subnets across AZs", "Security groups + NACLs in layers",
     "Flow logs on; private endpoints for PaaS"],
    "intermediate")],
  "cloud-misconfig": [(
    "The breach starter pack",
    "Top offenders: public storage, 0.0.0.0/0 security groups, exposed access keys in code, "
    "default credentials, unencrypted databases, logging disabled, and over-permissive IAM. "
    "Fix systemically: **IaC** (Terraform/Bicep) with scanned templates, **CSPM** drift "
    "alerts, and SCPs/Azure Policies that **prevent** the worst (e.g. deny public buckets).\n\n"
    "Prevention (guardrails) beats detection every time.",
    ["Know the top-7 misconfig list by heart", "IaC + scanning + drift alerts",
     "Prevent with policies, not just detect"],
    "beginner")],
  "cloud-threat-detection": [(
    "Detecting cloud attacks",
    "Watch: Console/API logins from new countries (impossible travel), `AttachUserPolicy` / "
    "new access keys, public-resource flips, unusual data egress, crypto-mining signals "
    "(new GPU instances, odd regions), and disabled logging. Correlate IdP + CloudTrail + "
    "workload signals into one timeline.\n\nAlert on the API calls attackers must make, not "
    "just IOCs.",
    ["Impossible travel + privilege APIs + egress spikes", "Disabled logging = escalation",
     "Detect attacker-mandatory API calls"],
    "advanced")],
  "grc": [(
    "GRC in plain terms",
    "**Governance** sets direction (policies, roles, risk appetite). **Risk** management "
    "identifies, assesses and treats risk. **Compliance** proves adherence (SOC 2, ISO, PCI). "
    "Artefacts: risk register, control catalogue, audit evidence, exception process.\n\n"
    "GRC turns security from heroics into a repeatable, auditable programme.",
    ["Governance directs, risk decides, compliance proves", "Risk register + evidence win audits",
     "Exceptions need expiry dates"],
    "beginner")],
  "nist-csf": [(
    "NIST CSF 2.0",
    "Six functions: **Govern** (strategy, oversight), **Identify** (assets, risks), "
    "**Protect** (controls), **Detect** (monitoring), **Respond** (IR), **Recover** "
    "(restoration). Tiers describe rigour; Profiles describe current vs target state — the "
    "gap is your roadmap.\n\nMap every initiative to a function or admit it's vanity.",
    ["GV/ID/PR/DE/RS/RC — say them in order", "Profiles turn gaps into roadmaps",
     "Every initiative maps to a function"],
    "beginner")],
  "iso27001": [(
    "ISO 27001 essentials",
    "An **ISMS**: risk-driven selection of **Annex A controls** (organisational, people, "
    "physical, technological), documented in the **Statement of Applicability**, with "
    "internal audits and management review. Certification audits check the system, not just "
    "the tech.\n\nClause 4–10 = the management engine; Annex A = the control menu.",
    ["ISMS = risk → controls → SoA → audit → improve", "Annex A has 4 themes, 93 controls",
     "Audits test the system, not vibes"],
    "intermediate")],
  "risk-assessment": [(
    "Assessing risk",
    "Steps: inventory **assets**, identify **threats/vulns**, estimate **likelihood × impact** "
    "(qualitative high/med/low or quantitative $), plot a **heat map**, then **treat**: "
    "mitigate, transfer (insurance), accept (formal sign-off), or avoid. Reassess on change.\n\n"
    "Accepted risks need an owner, a review date and a signature — or they're just ignored.",
    ["Likelihood × impact, then heat map", "Treat: mitigate/transfer/accept/avoid",
     "Acceptance needs owner + date + signature"],
    "beginner")],
  "security-policies": [(
    "Policies people follow",
    "Hierarchy: **policy** (management intent) → **standards** (mandatory specifics) → "
    "**procedures/guidelines** (how-to). Write short, testable rules ('MFA required for "
    "email and VPN') with owners and review dates. Acceptable use, passwords/passkeys, "
    "remote work, data classification and incident reporting are the starter set.\n\n"
    "Unenforced policy is liability with extra steps.",
    ["Policy → standard → procedure", "Short, testable, owned, dated",
     "Enforce or remove"],
    "beginner")],
  "privacy-dp": [(
    "GDPR essentials",
    "**Lawful basis** for processing, **minimisation** (collect only what's needed), purpose "
    "limitation, accuracy, storage limits, security, accountability. Individual **rights**: "
    "access, erasure, portability, objection. **Breach notification** within 72 hours to the "
    "authority. DPOs where required.\n\nPrivacy reviews belong in design, not after launch.",
    ["Lawful basis + minimisation + rights", "72-hour breach notification",
     "Privacy by design, not by apology"],
    "beginner")],
  "pci-hipaa": [(
    "PCI DSS and HIPAA",
    "**PCI DSS**: protect cardholder data — network segmentation (CDE!), no default creds, "
    "encrypt in transit/storage, restrict access, log everything, test regularly, never store "
    "full track data/CVV. **HIPAA**: PHI safeguards — administrative, physical, technical — "
    "plus breach notification and BAAs with vendors.\n\nScope ruthlessly: shrink the CDE and "
    "PHI footprint and compliance gets cheaper.",
    ["Segment the CDE; never store CVV/track data", "HIPAA = safeguards + BAAs + notification",
     "Shrink scope to shrink pain"],
    "intermediate")],
  "ai-security": [(
    "Securing AI systems",
    "New surfaces: **training data** (poisoning, privacy), **models** (extraction, inversion), "
    "**prompts/outputs** (injection, leakage), **agents/tools** (excessive agency), and the "
    "supply chain (pickled models, poisoned datasets). Controls: data governance, evals/red-"
    "teaming, output filtering, least-privilege tools, and logging of model interactions.\n\n"
    "Treat model output as untrusted input everywhere downstream.",
    ["Map data→model→prompt→agent→tool risks", "Red-team and eval before deploy",
     "Model output = untrusted input"],
    "advanced")],
  "prompt-injection": [(
    "Prompt injection",
    "**Direct**: user input overrides instructions ('ignore previous instructions…'). "
    "**Indirect**: poisoned web pages/docs the model reads issue the orders. Defences in "
    "layers: delimit + validate input, least-privilege tools with human confirmation for "
    "side effects, output filtering, and never letting the model see secrets it could leak.\n\n"
    "There is no complete fix — architect so injection can't reach dangerous tools.",
    ["Direct vs indirect injection", "Confirm side effects; least-privilege tools",
     "Assume injection succeeds; contain blast radius"],
    "advanced")],
  "ai-threat-modeling": [(
    "Threat modelling AI",
    "Apply **STRIDE** per component: Spoofing (fake data sources), Tampering (poisoning), "
    "Repudiation (missing model logs), Information disclosure (training-data extraction), "
    "DoS (expensive queries), Elevation (agent tool abuse). Draw the data flow: user → app → "
    "model → tools → stores, and attack each arrow.\n\nRe-model on every new tool or data "
    "source — the graph is the risk.",
    ["STRIDE each AI component and arrow", "Log model I/O for repudiation",
     "Re-model when tools/data change"],
    "advanced")],
  "appsec": [(
    "Application security",
    "Secure SDLC: **threat model** features, **review** risky code, **SAST** in the IDE/PR, "
    "**SCA** for dependencies, **DAST** against staging, secrets scanning, and secure "
    "defaults (auth, crypto, headers). Fix at the cheapest stage: design > code > prod.\n\n"
    "Track mean-time-to-remediate by severity — velocity with safety.",
    ["Model → review → SAST/SCA → DAST → monitor", "Defaults secure; secrets scanned",
     "Fix left, measure MTTR"],
    "intermediate")],
  "devsecops": [(
    "DevSecOps",
    "Shift left without slowing down: pipeline gates (fail on critical CVEs/secrets), signed "
    "images from minimal bases, **policy as code** (OPA/Conftest), short-lived deploy creds, "
    "and continuous runtime scanning. Developers adopt what is fast and explains the fix.\n\n"
    "Security findings need SLAs like bugs — or they rot in dashboards.",
    ["Gate pipelines on criticals + secrets", "Signed minimal images; policy as code",
     "Findings get SLAs or they rot"],
    "intermediate")],
  "zero-trust": [(
    "Zero trust",
    "'**Never trust, always verify**': identity-centric access, device health checks, "
    "**microsegmentation**, least-privilege per session, continuous authentication, and "
    "assume breach (encrypt + monitor east-west). Start with identity + MFA + Conditional "
    "Access, then segment the crown jewels.\n\nZero trust is a strategy with milestones, not "
    "a product you buy.",
    ["Identity + device + least privilege per session", "Microsegment; assume breach",
     "Milestones, not products"],
    "advanced")],
  "digital-identity": [(
    "Modern identity",
    "Beyond passwords: **MFA** everywhere, **passwordless** (passkeys/FIDO2), **SSO** via "
    "SAML/OIDC, **PAM** for admin vaulting + session recording, and **lifecycle** automation "
    "(joiner/mover/leaver in hours, not weeks). Review entitlements quarterly; orphaned "
    "accounts are attacker accounts.\n\nKill standing privilege: just-in-time elevation.",
    ["Passkeys > passwords; SSO + PAM + lifecycle", "Quarterly access reviews",
     "Just-in-time, not standing, privilege"],
    "intermediate")],
}
