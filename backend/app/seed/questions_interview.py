"""Interview-coach bank: 3 questions x 7 roles, rubric-graded."""
from __future__ import annotations

QUESTIONS_INTERVIEW = [
  # Junior Cybersecurity Analyst
  {"topic": "soc-intro", "qtype": "interview", "difficulty": 2, "interview_role": "junior-analyst",
   "prompt": "Walk me through how you'd triage a phishing alert from the moment it lands in your queue.",
   "options": None, "answer_key": {"summary": "Verify headers/URLs/attachments safely, check scope and user action, contain and report, document."},
   "rubric": [
     {"label": "safe analysis", "weight": 1, "concepts": ["header", "url", "sandbox", "defang", "attachment", "sender", "score"]},
     {"label": "scope + contain", "weight": 1, "concepts": ["scope", "other users", "clicked", "reset", "block", "quarantine"]},
     {"label": "document", "weight": 1, "concepts": ["ticket", "document", "report", "evidence", "timeline"]}],
   "explanation": "Strong answers show safe detonation, scoping beyond one mailbox, and clean documentation."},
  {"topic": "network-ports-protocols", "qtype": "interview", "difficulty": 1, "interview_role": "junior-analyst",
   "prompt": "Name five common ports and the services behind them.",
   "options": None, "answer_key": {"summary": "Any five correct pairs, e.g. 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS, 3389 RDP."},
   "rubric": [
     {"label": "port knowledge", "weight": 1, "concepts": ["22", "53", "80", "443", "3389", "25", "445"]},
     {"label": "service mapping", "weight": 1, "concepts": ["ssh", "dns", "http", "https", "rdp", "smtp", "smb"]}],
   "explanation": "Pair numbers with services and one risk each to stand out."},
  {"topic": "cia-triad", "qtype": "interview", "difficulty": 1, "interview_role": "junior-analyst",
   "prompt": "Explain the CIA triad with a real example for each leg.",
   "options": None, "answer_key": {"summary": "Confidentiality (leak), Integrity (tampering), Availability (outage) with concrete examples."},
   "rubric": [
     {"label": "three legs", "weight": 1, "concepts": ["confidentiality", "integrity", "availability"]},
     {"label": "examples", "weight": 1, "concepts": ["leak", "breach", "tamper", "deface", "ransomware", "ddos", "outage", "backup"]}],
   "explanation": "Definitions plus ransomware/leak/outage examples show applied understanding."},
  # SOC Analyst
  {"topic": "siem-fundamentals", "qtype": "interview", "difficulty": 3, "interview_role": "soc-analyst",
   "prompt": "Brute-force alert: 60 failed logons then success on a VPN account at 2 AM. Full walkthrough?",
   "options": None, "answer_key": {"summary": "Assume compromise: verify user, isolate sessions, reset creds + MFA, hunt lateral/Egress, escalate with timeline."},
   "rubric": [
     {"label": "assume breach", "weight": 1, "concepts": ["assume", "compromis", "success", "not false positive", "verify user"]},
     {"label": "contain", "weight": 1, "concepts": ["disable", "reset", "revoke", "session", "mfa", "isolate", "block ip"]},
     {"label": "hunt + report", "weight": 1, "concepts": ["hunt", "lateral", "edr", "timeline", "escalate", "ticket", "scope"]}],
   "explanation": "Success-after-spray is guilty until proven innocent: verify human, kill access, hunt wide."},
  {"topic": "windows-event-logs", "qtype": "interview", "difficulty": 2, "interview_role": "soc-analyst",
   "prompt": "Which Windows Event IDs do you pivot on during a suspected intrusion, and why?",
   "options": None, "answer_key": {"summary": "4624/4625 logons, 4688 processes with command line, 4697/7045 services, 1102 cleared logs, plus Sysmon."},
   "rubric": [
     {"label": "logon IDs", "weight": 1, "concepts": ["4624", "4625", "logon", "logon type"]},
     {"label": "execution + tamper", "weight": 1, "concepts": ["4688", "command line", "1102", "sysmon", "7045", "4697", "service"]}],
   "explanation": "Logons + process creation + persistence + log tampering, ideally with Sysmon depth."},
  {"topic": "incident-response", "qtype": "interview", "difficulty": 2, "interview_role": "soc-analyst",
   "prompt": "How do you decide between containing immediately versus watching an intruder longer?",
   "options": None, "answer_key": {"summary": "Contain fast when data/safety at risk or scope is clear; brief monitored delay only with approval to map full scope."},
   "rubric": [
     {"label": "contain triggers", "weight": 1, "concepts": ["contain", "data", "exfiltrat", "safety", "production", "risk", "scope clear"]},
     {"label": "monitored delay", "weight": 1, "concepts": ["monitor", "approval", "scope", "map", "evidence", "legal", "short"]}],
   "explanation": "Bias to containment; monitored delay is a deliberate, approved, time-boxed exception."},
  # Security Operations Analyst
  {"topic": "threat-detection", "qtype": "interview", "difficulty": 3, "interview_role": "secops-analyst",
   "prompt": "Design a detection for impossible-travel logons. Data, logic, tuning?",
   "options": None, "answer_key": {"summary": "Auth logs with geo/IP: velocity check between successive logons, VPN/proxy allowlists, tuned thresholds, tested on history."},
   "rubric": [
     {"label": "data + logic", "weight": 1, "concepts": ["auth log", "geo", "ip", "velocity", "distance", "time", "successive"]},
     {"label": "tuning", "weight": 1, "concepts": ["vpn", "proxy", "allowlist", "threshold", "false positive", "test", "history"]}],
   "explanation": "Velocity logic on geo-tagged auth events, VPN-aware, replay-tested before alerting."},
  {"topic": "log-analysis", "qtype": "interview", "difficulty": 2, "interview_role": "secops-analyst",
   "prompt": "Password spraying vs brute force — how do they look different in logs?",
   "options": None, "answer_key": {"summary": "Brute force: many attempts, one account, one source. Spray: few attempts each across many accounts, often distributed."},
   "rubric": [
     {"label": "brute force shape", "weight": 1, "concepts": ["one account", "many attempts", "single user", "one source", "lockout"]},
     {"label": "spray shape", "weight": 1, "concepts": ["many accounts", "many users", "few", "distributed", "evade", "lockout"]}],
   "explanation": "Vertical (one user, many tries) vs horizontal (many users, few tries)."},
  {"topic": "security-monitoring", "qtype": "interview", "difficulty": 2, "interview_role": "secops-analyst",
   "prompt": "What metrics prove a SOC is improving quarter over quarter?",
   "options": None, "answer_key": {"summary": "Falling MTTD/MTTR, SLA compliance, FP rate down, coverage up, repeat-incident rate down."},
   "rubric": [
     {"label": "time metrics", "weight": 1, "concepts": ["mttd", "mttr", "dwell", "sla", "triage time"]},
     {"label": "quality metrics", "weight": 1, "concepts": ["false positive", "coverage", "repeat", "escalation", "accuracy"]}],
   "explanation": "Faster + more accurate + wider coverage + fewer repeats."},
  # Cloud Security Engineer
  {"topic": "cloud-misconfig", "qtype": "interview", "difficulty": 2, "interview_role": "cloud-security-engineer",
   "prompt": "Audit an AWS account in 30 minutes. What do you check first?",
   "options": None, "answer_key": {"summary": "Public S3, open security groups, IAM wildcards/keys, CloudTrail/GuardDuty status, root MFA, logging."},
   "rubric": [
     {"label": "exposure checks", "weight": 1, "concepts": ["public", "s3", "security group", "0.0.0.0", "open", "internet"]},
     {"label": "identity + logging", "weight": 1, "concepts": ["iam", "root", "mfa", "key", "cloudtrail", "guardduty", "policy"]}],
   "explanation": "Exposure first (storage, network), then identity and whether logging even exists."},
  {"topic": "iam", "qtype": "interview", "difficulty": 3, "interview_role": "cloud-security-engineer",
   "prompt": "An app needs nightly S3 exports. Design the access securely.",
   "options": None, "answer_key": {"summary": "Dedicated role, least-privilege bucket/prefix policy, no static keys, scheduled job identity, monitored with alerts."},
   "rubric": [
     {"label": "role not keys", "weight": 1, "concepts": ["role", "no keys", "static", "instance role", "oidc", "federat"]},
     {"label": "least privilege + monitor", "weight": 1, "concepts": ["least privilege", "prefix", "bucket policy", "monitor", "alert", "cloudtrail"]}],
   "explanation": "Scoped role + prefix-limited policy + monitored automation identity."},
  {"topic": "cloud-threat-detection", "qtype": "interview", "difficulty": 3, "interview_role": "cloud-security-engineer",
   "prompt": "CloudTrail shows AttachUserPolicy from a new country at 3 AM. Response?",
   "options": None, "answer_key": {"summary": "Treat as compromise: revoke sessions/keys, remove policy, review all actions in window, check persistence, escalate."},
   "rubric": [
     {"label": "assume compromise", "weight": 1, "concepts": ["compromis", "impossible", "anomaly", "suspicious", "assume"]},
     {"label": "revoke + review", "weight": 1, "concepts": ["revoke", "disable", "remove policy", "keys", "review", "window", "persistence"]}],
   "explanation": "Privilege-grant from nowhere = incident: kill access, scope the window, hunt persistence."},
  # Penetration Tester
  {"topic": "pentesting", "qtype": "interview", "difficulty": 2, "interview_role": "pentester",
   "prompt": "Before touching a target, what must be agreed in writing?",
   "options": None, "answer_key": {"summary": "Authorisation, scope (hosts/accounts), window, allowed/forbidden techniques, data handling, contacts, reporting."},
   "rubric": [
     {"label": "auth + scope", "weight": 1, "concepts": ["authoris", "permission", "scope", "in scope", "out of scope", "window"]},
     {"label": "rules + handling", "weight": 1, "concepts": ["rules of engagement", "allowed", "forbidden", "data handling", "contact", "report"]}],
   "explanation": "No written scope = no test. Ever."},
  {"topic": "webapp-security", "qtype": "interview", "difficulty": 3, "interview_role": "pentester",
   "prompt": "How do you test for broken access control efficiently?",
   "options": None, "answer_key": {"summary": "Two accounts of different roles: replay each request cross-role, test IDOR by swapping IDs, check direct object URLs and hidden endpoints."},
   "rubric": [
     {"label": "multi-role testing", "weight": 1, "concepts": ["two accounts", "roles", "low privilege", "admin", "replay", "cross"]},
     {"label": "idor + direct access", "weight": 1, "concepts": ["idor", "swap id", "object", "direct", "forced browsing", "hidden"]}],
   "explanation": "Two roles + ID swapping + forced browsing finds most access bugs fast."},
  {"topic": "ethical-hacking", "qtype": "interview", "difficulty": 2, "interview_role": "pentester",
   "prompt": "Mid-test you find customer PII beyond scope. What do you do?",
   "options": None, "answer_key": {"summary": "Stop, minimise access, protect the data, notify the client contact immediately, document — never exfiltrate or share."},
   "rubric": [
     {"label": "stop + protect", "weight": 1, "concepts": ["stop", "minimise", "minimize", "protect", "do not download", "no exfiltrat"]},
     {"label": "notify + document", "weight": 1, "concepts": ["notify", "contact", "client", "document", "report", "immediately"]}],
   "explanation": "Stop, protect, notify, document. Curiosity ends careers."},
  # GRC Analyst
  {"topic": "risk-assessment", "qtype": "interview", "difficulty": 2, "interview_role": "grc-analyst",
   "prompt": "A team wants a risk exception for an unpatched legacy server. How do you handle it?",
   "options": None, "answer_key": {"summary": "Assess likelihood/impact with compensating controls, time-box it, get formal sign-off with owner and review date."},
   "rubric": [
     {"label": "assess + compensate", "weight": 1, "concepts": ["assess", "impact", "likelihood", "compensating", "control", "segment", "mitigat"]},
     {"label": "formal exception", "weight": 1, "concepts": ["sign-off", "signoff", "approve", "owner", "expiry", "review date", "time"]}],
   "explanation": "Risk exceptions are time-boxed, owned, compensated — not permanent shrugs."},
  {"topic": "nist-csf", "qtype": "interview", "difficulty": 1, "interview_role": "grc-analyst",
   "prompt": "Explain NIST CSF 2.0 to a non-technical executive in 60 seconds.",
   "options": None, "answer_key": {"summary": "Six functions from strategy to recovery that organise all security work and expose gaps."},
   "rubric": [
     {"label": "functions", "weight": 1, "concepts": ["govern", "identify", "protect", "detect", "respond", "recover"]},
     {"label": "business value", "weight": 1, "concepts": ["gap", "roadmap", "organise", "organize", "priorit", "risk", "business"]}],
   "explanation": "Functions in order + 'it turns gaps into a funded roadmap' lands with boards."},
  {"topic": "security-policies", "qtype": "interview", "difficulty": 2, "interview_role": "grc-analyst",
   "prompt": "What makes a security policy actually work instead of shelfware?",
   "options": None, "answer_key": {"summary": "Short testable rules, clear ownership, enforcement, exceptions process, training, regular review."},
   "rubric": [
     {"label": "clarity + ownership", "weight": 1, "concepts": ["short", "clear", "testable", "owner", "roles"]},
     {"label": "enforce + maintain", "weight": 1, "concepts": ["enforce", "exception", "training", "review", "audit"]}],
   "explanation": "Clear, owned, enforced, trained and reviewed — or it's liability paperwork."},
  # Security Engineer
  {"topic": "firewalls-network-security", "qtype": "interview", "difficulty": 3, "interview_role": "security-engineer",
   "prompt": "Design network segmentation for web/app/DB with a VPN-admin path.",
   "options": None, "answer_key": {"summary": "DMZ web, isolated app, restricted DB, admin via VPN+MFA jump host, default-deny everywhere, logged."},
   "rubric": [
     {"label": "tiered zones", "weight": 1, "concepts": ["dmz", "app", "database", "tier", "segment", "zone", "isolated"]},
     {"label": "admin + deny", "weight": 1, "concepts": ["vpn", "jump", "bastion", "mfa", "default deny", "deny all", "log"]}],
   "explanation": "Three tiers + VPN'd admin path + default-deny + logging."},
  {"topic": "appsec", "qtype": "interview", "difficulty": 3, "interview_role": "security-engineer",
   "prompt": "Where do you put security gates in a CI/CD pipeline without blocking developers?",
   "options": None, "answer_key": {"summary": "Fast checks early (secrets, SAST, SCA on PR), heavier DAST on staging, policy gates on deploy, runtime monitoring after."},
   "rubric": [
     {"label": "shift left fast", "weight": 1, "concepts": ["secret", "sast", "sca", "pr", "early", "fast", "lint"]},
     {"label": "stage + runtime", "weight": 1, "concepts": ["dast", "staging", "deploy", "policy", "runtime", "monitor"]}],
   "explanation": "Seconds-early, minutes-pre-deploy, continuous-after — with SLAs not blockages."},
  {"topic": "windows-security", "qtype": "interview", "difficulty": 2, "interview_role": "security-engineer",
   "prompt": "Baseline hardening for a Windows server fleet?",
   "options": None, "answer_key": {"summary": "Patching, Defender + ASR, firewall, LAPS, disabled defaults, logging to SIEM, CIS/GPO baselines."},
   "rubric": [
     {"label": "core controls", "weight": 1, "concepts": ["patch", "defender", "firewall", "laps", "uac", "bitlocker"]},
     {"label": "managed baseline", "weight": 1, "concepts": ["gpo", "cis", "baseline", "siem", "log", "audit"]}],
   "explanation": "Patch + protect + privileged-access hygiene, enforced as code and monitored."},
]
