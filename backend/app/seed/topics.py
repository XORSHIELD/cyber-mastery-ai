"""65 topic shells + full lessons for Foundations and Networking."""
from __future__ import annotations

# slug, title, category, level, description
TOPICS = [
  # --- Foundations ---
  ("intro-cybersecurity", "Introduction to Cybersecurity", "Foundations", "beginner",
   "What cybersecurity protects, who the adversaries are, and how the defensive and offensive disciplines fit together."),
  ("cia-triad", "CIA Triad", "Foundations", "beginner",
   "Confidentiality, Integrity and Availability — the three goals every security control serves."),
  ("security-principles", "Cybersecurity Principles", "Foundations", "beginner",
   "Least privilege, defence in depth, fail securely, separation of duties and other design principles."),
  ("security-controls", "Security Controls", "Foundations", "beginner",
   "Administrative, technical and physical controls — and preventive, detective and corrective purposes."),
  ("threats-vulns-risks", "Threats, Vulnerabilities and Risks", "Foundations", "beginner",
   "Threat actors, attack vectors, vulnerabilities, exploits and how risk combines likelihood with impact."),
  ("auth-authz", "Authentication and Authorization", "Foundations", "beginner",
   "Proving who you are (authentication, MFA) versus what you're allowed to do (authorization)."),
  ("encryption-crypto", "Encryption and Cryptography", "Foundations", "intermediate",
   "Symmetric and asymmetric encryption, hashing, digital signatures, certificates and TLS."),
  # --- Networking ---
  ("networking-fundamentals", "Networking Fundamentals", "Networking", "beginner",
   "How devices communicate: packets, addresses, switches, routers and the client-server model."),
  ("tcpip-model", "TCP/IP Model", "Networking", "beginner",
   "The four-layer TCP/IP model that runs the internet, and how data encapsulates down the stack."),
  ("osi-model", "OSI Model", "Networking", "beginner",
   "The seven-layer OSI reference model analysts use to describe exactly where a problem or attack sits."),
  ("ip-subnetting", "IP Addressing and Subnetting", "Networking", "intermediate",
   "IPv4 addresses, CIDR notation, subnet masks and carving networks into subnets."),
  ("dns-dhcp-http", "DNS, DHCP and HTTP/HTTPS", "Networking", "beginner",
   "The three everyday protocols: names to addresses, automatic configuration, and the web itself."),
  ("tcp-udp", "TCP and UDP", "Networking", "beginner",
   "Reliable connection-oriented TCP versus fast connectionless UDP — and when each wins."),
  ("network-ports-protocols", "Network Ports and Protocols", "Networking", "beginner",
   "The port numbers and protocols every analyst must know cold: 22, 53, 80, 443, 3389 and friends."),
  ("firewalls-network-security", "Firewalls and Network Security", "Networking", "intermediate",
   "Packet filtering, stateful inspection, zones, IDS/IPS and segmenting networks that survive attacks."),
  ("wireshark-packets", "Wireshark and Packet Analysis", "Networking", "intermediate",
   "Reading packets: captures, display filters, the TCP handshake and spotting anomalies in traffic."),
  # --- Operating Systems ---
  ("linux-fundamentals", "Linux Fundamentals", "Operating Systems", "beginner",
   "The filesystem, essential commands and thinking in pipes — the analyst's home turf."),
  ("linux-admin", "Linux Administration", "Operating Systems", "intermediate",
   "Users, services, packages, logs and keeping a Linux box healthy and auditable."),
  ("linux-permissions", "Linux Permissions", "Operating Systems", "beginner",
   "Read/write/execute for user/group/other, octal notation, sudo and why 777 is a red flag."),
  ("windows-admin", "Windows Administration", "Operating Systems", "beginner",
   "Managing Windows at work: accounts, services, shares, Group Policy and remote admin."),
  ("windows-security", "Windows Security", "Operating Systems", "intermediate",
   "Defender, firewalls, UAC, BitLocker and hardening a Windows estate."),
  ("windows-event-logs", "Windows Event Logs", "Operating Systems", "intermediate",
   "Security, System and Sysmon logs — Event IDs 4624, 4625, 4688 and reading a compromise."),
  ("cli-operations", "Command-Line Operations", "Operating Systems", "beginner",
   "Files, text processing, networking and process commands analysts run daily."),
  ("bash-powershell", "Bash and PowerShell", "Operating Systems", "intermediate",
   "Scripting both shells: loops, conditions, parsing output and safe automation."),
  # --- Security Operations ---
  ("soc-intro", "Security Operations Centre (SOC)", "Security Operations", "beginner",
   "How a SOC runs: tiers, shifts, SLAs, escalation and the analyst's daily rhythm."),
  ("siem-fundamentals", "SIEM Fundamentals", "Security Operations", "beginner",
   "Collecting, normalising and correlating logs into alerts worth a human's time."),
  ("log-analysis", "Log Analysis", "Security Operations", "intermediate",
   "Reading authentication, web, firewall and endpoint logs to separate noise from signal."),
  ("threat-detection", "Threat Detection", "Security Operations", "intermediate",
   "Detection rules, baselines, anomaly spotting and tuning out false positives."),
  ("incident-response", "Incident Response", "Security Operations", "intermediate",
   "Preparation to lessons-learned: the lifecycle that turns chaos into procedure."),
  ("security-monitoring", "Security Monitoring", "Security Operations", "beginner",
   "What to watch, how to prioritise, and metrics that prove the SOC works."),
  ("iocs", "Indicators of Compromise (IoCs)", "Security Operations", "beginner",
   "Hashes, IPs, domains and patterns that say 'we were breached' — and their limits."),
  ("threat-intel", "Threat Intelligence", "Security Operations", "intermediate",
   "Strategic, operational and tactical intel; feeds, attribution and acting on intel."),
  ("malware-analysis", "Malware Analysis Fundamentals", "Security Operations", "advanced",
   "Static vs dynamic analysis, sandboxing, strings, and safe handling of malware."),
  ("digital-forensics", "Digital Forensics", "Security Operations", "advanced",
   "Order of volatility, disk and memory forensics, timelines and chain of custody."),
  # --- Offensive Security ---
  ("ethical-hacking", "Ethical Hacking", "Offensive Security", "beginner",
   "Rules of engagement, scope, authorisation and the hacker mindset used lawfully."),
  ("pentesting", "Penetration Testing", "Offensive Security", "intermediate",
   "Test phases, methodologies, reporting and retesting — hacking with a contract."),
  ("recon", "Reconnaissance", "Offensive Security", "beginner",
   "Passive and active recon: OSINT, DNS, scanning and mapping a target you own or are hired to test."),
  ("vuln-assessment", "Vulnerability Assessment", "Offensive Security", "beginner",
   "Finding, ranking (CVSS) and tracking vulnerabilities without exploiting them."),
  ("webapp-security", "Web Application Security", "Offensive Security", "intermediate",
   "How web apps break: sessions, input handling, access control and logic flaws."),
  ("owasp-top10", "OWASP Top 10", "Offensive Security", "intermediate",
   "The industry's top web risks: injection, broken access control, crypto failures and more."),
  ("sqli", "SQL Injection", "Offensive Security", "intermediate",
   "How unsanitised input becomes database access — and parameterised queries that stop it."),
  ("xss", "Cross-Site Scripting", "Offensive Security", "intermediate",
   "Reflected, stored and DOM XSS: stealing sessions through other users' browsers."),
  ("auth-vulns", "Authentication Vulnerabilities", "Offensive Security", "intermediate",
   "Credential stuffing, brute force, weak sessions, MFA gaps and safe login design."),
  ("burp-nmap", "Burp Suite and Nmap", "Offensive Security", "beginner",
   "The two tools in every tester's kit: intercepting web traffic and mapping networks."),
  # --- Cloud Security ---
  ("cloud-fundamentals", "Cloud Computing Fundamentals", "Cloud Security", "beginner",
   "Shared responsibility, IAM basics, regions, and why cloud misconfiguration dominates breaches."),
  ("aws-security", "AWS Security", "Cloud Security", "intermediate",
   "GuardDuty, CloudTrail, Security Groups, least-privilege IAM and S3 done safely."),
  ("azure-security", "Microsoft Azure Security", "Cloud Security", "intermediate",
   "Defender for Cloud, Entra ID, NSGs, Key Vault and Azure logging that matters."),
  ("iam", "Identity and Access Management", "Cloud Security", "intermediate",
   "Users, roles, policies, federation, SSO and the keys-to-the-kingdom discipline."),
  ("cloud-networking", "Cloud Networking", "Cloud Security", "intermediate",
   "VPCs/VNets, subnets, security groups, private endpoints and flow logs."),
  ("cloud-misconfig", "Cloud Misconfiguration", "Cloud Security", "beginner",
   "Public buckets, open security groups, exposed keys — the breach starter pack."),
  ("cloud-threat-detection", "Cloud Threat Detection", "Cloud Security", "advanced",
   "CloudTrail analysis, impossible travel in SSO logs, and runtime threat detection."),
  # --- Governance & Risk ---
  ("grc", "Governance, Risk and Compliance", "Governance & Risk", "beginner",
   "Policies, risk registers, audits and proving security to people who sign budgets."),
  ("nist-csf", "NIST Cybersecurity Framework", "Governance & Risk", "beginner",
   "Govern, Identify, Protect, Detect, Respond, Recover — the common language of programmes."),
  ("iso27001", "ISO 27001", "Governance & Risk", "intermediate",
   "The ISMS standard: Annex A controls, SoA, and what certification actually audits."),
  ("risk-assessment", "Risk Assessment", "Governance & Risk", "beginner",
   "Assets, threats, likelihood × impact, heat maps and treating risk four ways."),
  ("security-policies", "Security Policies", "Governance & Risk", "beginner",
   "Writing policies people follow: acceptable use, passwords, remote work, data handling."),
  ("privacy-dp", "Privacy and Data Protection", "Governance & Risk", "beginner",
   "GDPR essentials: lawful basis, minimisation, rights, breaches and DPOs."),
  ("pci-hipaa", "PCI DSS and HIPAA Fundamentals", "Governance & Risk", "intermediate",
   "Card-data and health-data rules every analyst in those sectors must respect."),
  # --- Advanced & Emerging ---
  ("ai-security", "Artificial Intelligence Security", "Advanced & Emerging", "advanced",
   "Securing AI systems and using AI securely: data leakage, model risks, governance."),
  ("prompt-injection", "Prompt Injection", "Advanced & Emerging", "advanced",
   "How crafted input hijacks LLM behaviour — direct, indirect, and the defences that work."),
  ("ai-threat-modeling", "AI Threat Modelling", "Advanced & Emerging", "advanced",
   "STRIDE for AI: threat modelling data pipelines, models, agents and tools."),
  ("appsec", "Application Security", "Advanced & Emerging", "intermediate",
   "Secure SDLC: threat modelling, code review, SAST/DAST and secure defaults."),
  ("devsecops", "DevSecOps", "Advanced & Emerging", "intermediate",
   "Shifting security left: pipelines, secrets, image scanning and policy as code."),
  ("zero-trust", "Zero Trust Architecture", "Advanced & Emerging", "advanced",
   "Never trust, always verify: identity-centric design, microsegmentation, continuous auth."),
  ("digital-identity", "Digital Identity and Access Management", "Advanced & Emerging", "intermediate",
   "Modern identity: MFA, passwordless, privileged access and lifecycle management."),
]

# slug -> [(title, body_md, key_points, level)]
LESSONS: dict[str, list[tuple[str, str, list[str], str]]] = {
  "intro-cybersecurity": [(
    "What cybersecurity actually protects",
    "Cybersecurity protects **systems, networks and data** against theft, damage and "
    "disruption. Think in three parts: the **assets** (data, accounts, infrastructure), the "
    "**adversaries** (cybercriminals, insiders, hacktivists, nation-states), and the "
    "**defences** (people, process, technology).\n\nDefence splits into **blue team** "
    "(detect and respond: SOC, forensics, hardening) and **red team** (test by attacking "
    "with permission: penetration testing). Most careers start blue: analyst roles teach you "
    "how systems fail, which is the foundation for everything else.",
    ["Assets, adversaries, defences — the three parts of every security problem",
     "Blue team detects/responds; red team tests with permission",
     "Most careers start in defensive analysis roles"],
    "beginner",
  )],
  "cia-triad": [(
    "Confidentiality, Integrity, Availability",
    "**Confidentiality** keeps secrets secret (encryption, access control). **Integrity** "
    "keeps data trustworthy (hashing, signatures, change control) — a bank balance that "
    "silently changes is an integrity failure even if nobody 'stole' it. **Availability** "
    "keeps systems reachable (redundancy, backups, DDoS protection).\n\nInterviewers love "
    "asking which leg a scenario breaks: ransomware hits **availability** (and "
    "confidentiality if data is exfiltrated); defaced web pages hit **integrity**; a leaked "
    "database hits **confidentiality**.",
    ["Confidentiality = secrecy; Integrity = trustworthiness; Availability = reachability",
     "Map every incident to the leg it breaks",
     "Controls usually serve one leg primarily"],
    "beginner",
  )],
  "security-principles": [(
    "Principles that guide every design",
    "**Least privilege**: grant only the access a task needs, nothing more. **Defence in "
    "depth**: layer controls so one failure isn't fatal (firewall + patching + MFA + "
    "monitoring). **Fail securely**: when something errors, deny access rather than grant "
    "it. **Separation of duties**: split sensitive actions (requester vs approver). "
    "**Security by default** and **complete mediation** (check every access, every time) "
    "round out the set.\n\nWhen reviewing any design, ask: who can access this, what happens "
    "when it fails, and what catches it if the first control breaks?",
    ["Least privilege, defence in depth, fail securely, separation of duties",
     "Assume each layer fails; design the next one",
     "Deny by default on errors and unknown cases"],
    "beginner",
  )],
  "security-controls": [(
    "Types and purposes of controls",
    "By **type**: **administrative** (policies, training, background checks), **technical** "
    "(firewalls, encryption, MFA — enforced by systems), **physical** (locks, badges, "
    "cameras). By **purpose**: **preventive** (stop it), **detective** (spot it: IDS, logs, "
    "audits), **corrective** (fix it: backups, patches, incident response), plus "
    "deterrent, compensating and recovery flavours.\n\nA firewall is technical + preventive; "
    "a SIEM alert is technical + detective; a restore from backup is corrective. Exams test "
    "this matrix constantly.",
    ["Administrative / technical / physical describes how; preventive / detective / corrective describes why",
     "Firewall = preventive; SIEM alert = detective; restore = corrective",
     "Strong programmes cover every cell of the matrix"],
    "beginner",
  )],
  "threats-vulns-risks": [(
    "Threats, vulnerabilities and risk",
    "A **threat** is anything that could cause harm (actor + capability + intent). A "
    "**vulnerability** is a weakness that could be exploited (unpatched service, weak "
    "password, misconfiguration). An **exploit** uses a vulnerability; the **attack vector** "
    "is the path in (phishing, exposed RDP, supply chain). **Risk = likelihood × impact** — "
    "a critical bug on an isolated lab machine is low risk; a medium bug on internet-facing "
    "payment servers is high risk.\n\nThreat actors differ by motive: cybercriminals (money), "
    "insiders (access + grievance), hacktivists (message), nation-states (espionage).",
    ["Threat = who/what could harm; vulnerability = weakness; exploit = use of it",
     "Risk = likelihood × impact, always in context",
     "Know actor motives — they predict targets and methods"],
    "beginner",
  )],
  "auth-authz": [(
    "Authentication vs authorization",
    "**Authentication (AuthN)** proves identity: something you know (password), have "
    "(phone/token) or are (fingerprint). **MFA** combines two or more factors so one stolen "
    "secret isn't enough — authenticator apps and hardware keys beat SMS. **Authorization "
    "(AuthZ)** decides what an authenticated identity may do, via permissions, roles "
    "(RBAC) and policies.\n\nClassic failures: password reuse + credential stuffing "
    "(AuthN), and IDOR/broken access control where changing `user_id=123` to `124` shows "
    "someone else's data (AuthZ).",
    ["AuthN = who are you; AuthZ = what may you do",
     "MFA with app/hardware keys beats SMS",
     "Test both: can attackers log in as others, or reach others' data?"],
    "beginner",
  )],
  "encryption-crypto": [(
    "Encryption, hashing and TLS",
    "**Symmetric** encryption (AES) uses one shared key — fast, ideal for bulk data. "
    "**Asymmetric** (RSA, elliptic curve) uses public/private key pairs — slower, ideal for "
    "key exchange and signatures. **Hashing** (SHA-256, bcrypt for passwords) is one-way: it "
    "proves integrity, it doesn't encrypt. **Digital signatures** prove authenticity + "
    "integrity using the sender's private key.\n\n**TLS** combines them: asymmetric handshake "
    "to agree a symmetric session key, then fast encrypted traffic — the padlock on HTTPS. "
    "Never roll your own crypto; use vetted libraries and current algorithms.",
    ["AES = symmetric bulk; RSA/ECC = key exchange + signatures",
     "Hashing is one-way integrity, not encryption",
     "TLS = asymmetric handshake, symmetric session; never DIY crypto"],
    "intermediate",
  )],
  # --- Networking (deep) ---
  "networking-fundamentals": [
    ("Packets, switches, routers and addresses",
     "Data travels in **packets**: chunks of bytes with **headers** (source/destination, "
     "protocol info) and a **payload**. On a local network, a **switch** forwards frames by "
     "**MAC address** (layer 2). Between networks, a **router** forwards packets by **IP "
     "address** (layer 3). Your home router does both, plus NAT.\n\nThe **client-server "
     "model** dominates: your browser (client) requests, a server responds. Every SOC alert "
     "boils down to: which client talked to which server, over what protocol and port, and "
     "was that normal?",
     ["Packets = headers + payload; switches use MACs, routers use IPs",
      "Client requests, server responds — learn to read both directions",
      "Every alert is: who talked to whom, how, and was it normal?"],
     "beginner"),
    ("Bandwidth, latency and common topologies",
     "**Bandwidth** is capacity (bits/sec); **latency** is delay (ms); **jitter** is latency "
     "variation. Congestion, distance and overloaded devices raise latency — analysts check "
     "these before blaming 'the firewall'. Common layouts: **star** (everything via central "
     "switch), **LAN/WAN** split, and segmented designs with a **DMZ** for public-facing "
     "servers between the internet and the internal network.",
     ["Bandwidth = how much; latency = how fast; jitter = how steady",
      "DMZ hosts public servers between two firewalls",
      "Rule out network health before security conclusions"],
     "beginner"),
  ],
  "tcpip-model": [(
    "The four layers that run the internet",
    "From top to bottom: **Application** (HTTP, DNS, SSH — what users/apps speak), "
    "**Transport** (TCP/UDP — ports, reliability), **Internet** (IP — addressing and "
    "routing), **Link/Network Access** (Ethernet, Wi-Fi — physical delivery). Sending data "
    "**encapsulates**: each layer wraps the previous payload with its own header.\n\n"
    "Troubleshoot top-down or bottom-up: `ping` tests the Internet layer; `curl` failing "
    "while ping works points at Transport/Application (port closed? service down? TLS?).",
    ["Application / Transport / Internet / Link — data encapsulates downward",
     "Ping = Internet layer; port/service checks = Transport and up",
     "Name the layer and you've halved the problem"],
    "beginner",
  )],
  "osi-model": [(
    "All seven layers, and why analysts cite them",
    "**7 Application, 6 Presentation, 5 Session, 4 Transport, 3 Network, 2 Data Link, "
    "1 Physical.** Mnemonic: *All People Seem To Need Data Processing*. What matters: "
    "Layer 4 = TCP/UDP ports; Layer 3 = IP routing; Layer 2 = MAC switching; Layer 7 = "
    "the actual application data (HTTP, DNS queries).\n\nAnalysts use layers as coordinates: "
    "'a Layer 7 DDoS on the login page' vs 'Layer 3/4 SYN flood' imply totally different "
    "mitigations. Firewalls classically filter at 3/4; WAFs and proxies inspect at 7.",
    ["7→1: Application … Transport(4, ports) … Network(3, IP) … Data Link(2, MAC) … Physical",
     "Layers are coordinates for problems and attacks",
     "Firewall = L3/L4; WAF/proxy = L7 inspection"],
    "beginner",
  )],
  "ip-subnetting": [
    ("IPv4 addresses and CIDR",
     "An IPv4 address is 32 bits written as four octets (`192.168.1.10`). **CIDR** notation "
     "(`192.168.1.0/24`) says how many leading bits are the **network** portion; the rest "
     "identify **hosts**. /24 = 256 addresses; /16 = 65,536; /32 = one host. **Private** "
     "ranges (`10/8`, `172.16/12`, `192.168/16`) are not internet-routable; **APIPA** "
     "`169.254/16` means DHCP failed.\n\nRead alerts in CIDR: `10.4.7.200/24` under attack "
     "means the local subnet `10.4.7.0–255` is your scope, and `.0` (network) / `.255` "
     "(broadcast) aren't assignable hosts.",
     ["CIDR prefix = network bits; remainder = hosts",
      "Private: 10/8, 172.16/12, 192.168/16; 169.254/16 = DHCP failure",
      "Scope incidents by subnet, not single IPs"],
     "intermediate"),
    ("Subnet masks and carving subnets",
     "A **subnet mask** (`255.255.255.0` = /24) marks network vs host bits. AND the address "
     "with the mask to get the **network address**; hosts = 2^(host bits) − 2. To subnet: "
     "borrow host bits — splitting a /24 into two /25s gives `x.0–127` and `x.128–255` "
     "(each .0 network, .127/.255 broadcast).\n\nWhy analysts care: firewall rules, "
     "allow-lists and SIEM scoping are all written in CIDR. `Allow 10.20.0.0/16 to DB on "
     "5432` is precise; `allow 10.20.1.55` breaks when DHCP reassigns.",
     ["Network address = IP AND mask; usable hosts = 2^n − 2",
      "Borrow bits to split; each half keeps its own .0 and broadcast",
      "Write rules in CIDR ranges, not single DHCP addresses"],
     "intermediate"),
  ],
  "dns-dhcp-http": [
    ("DNS and DHCP",
     "**DNS** resolves names to IPs: your stub resolver asks a recursive resolver, which "
     "walks root → TLD → authoritative servers and caches the answer. Record types: **A** "
     "(IPv4), **AAAA** (IPv6), **CNAME** (alias), **MX** (mail), **TXT** (SPF/DKIM, "
     "verification). **DNS tunneling** exfiltrates data inside queries — watch for long, "
     "high-entropy subdomains.\n\n**DHCP** auto-assigns IP, mask, gateway and DNS "
     "(DORA: Discover, Offer, Request, ACK). A rogue DHCP server can redirect a whole "
     "subnet's traffic — enable DHCP snooping on switches.",
     ["DNS: A/AAAA/CNAME/MX/TXT; cache + TTL shape what you see in logs",
      "Long random subdomains can mean DNS tunneling",
      "DHCP = DORA; rogue servers redirect traffic"],
     "beginner"),
    ("HTTP and HTTPS",
     "**HTTP** is the web's request/response protocol: methods (**GET** read, **POST** "
     "submit, plus PUT/DELETE/PATCH), status codes (**2xx** ok, **3xx** redirect, **4xx** "
     "client error, **5xx** server error), headers and bodies. **HTTPS** = HTTP inside TLS "
     "on port **443** — encrypted and authenticated.\n\nFor analysts: method + URL + status "
     "+ user-agent in web logs tells the story. Bursts of 404s = directory probing; 500s "
     "after input = possible injection attempts; odd user-agents = tooling, not browsers.",
     ["Methods: GET/POST/…; statuses: 2xx/3xx/4xx/5xx",
      "HTTPS = HTTP + TLS on 443",
      "404 bursts = probing; 500s after input = investigate"],
     "beginner"),
  ],
  "tcp-udp": [(
    "TCP vs UDP, ports and the handshake",
    "**TCP** is connection-oriented: the **three-way handshake** (SYN → SYN-ACK → ACK) opens "
    "a session, then sequence numbers guarantee ordered, reliable delivery. **UDP** skips "
    "all that — fast, unordered, best-effort. Rule of thumb: files, web, mail, logins need "
    "TCP; voice, video, gaming and DNS queries prefer UDP.\n\n**Ports** (0–65535) address "
    "services on a host: 0–1023 well-known (need privilege), 1024–49151 registered, "
    "49152+ ephemeral (client source ports). A connection = src IP:port + dst IP:port + "
    "protocol — the 5-tuple analysts pivot on.",
    ["TCP: SYN→SYN-ACK→ACK, reliable+ordered; UDP: fast, best-effort",
     "Ports 0–1023 well-known; clients use ephemeral 49152+",
     "Pivot on the 5-tuple: protosrc/dst IP:port"],
    "beginner",
  )],
  "network-ports-protocols": [
    ("Must-know ports part 1: the everyday ten",
     "Burn these in: **20/21 FTP** (plain-text, legacy), **22 SSH** (secure remote shell, "
     "SCP/SFTP), **23 Telnet** (plain-text, never expose), **25 SMTP** (mail relay), **53 "
     "DNS** (TCP+UDP), **67/68 DHCP**, **69 TFTP** (trivial, unauthenticated — attacker "
     "favourite), **80 HTTP**, **110 POP3 / 143 IMAP** (mail retrieval), **443 HTTPS**.\n\n"
     "Exam/interview trick: pair each with its **protocol** (TCP/UDP) and **risk**. "
     "Unexpected 23 or 69 open = finding. DNS on anything except 53 = investigate.",
     ["22 SSH, 53 DNS, 80 HTTP, 443 HTTPS — the core four",
      "23 Telnet and 69 TFTP open = instant findings",
      "Always pair port + protocol + risk"],
     "beginner"),
    ("Must-know ports part 2: infrastructure and Windows",
     "**123 NTP** (UDP time —required for log correlation), **135–139/445 SMB** (Windows "
     "sharing; 445 = EternalBlue's door — never internet-facing), **389 LDAP / 636 LDAPS**, "
     "**1433 MSSQL, 3306 MySQL, 5432 PostgreSQL** (databases stay private), **3389 RDP** "
     "(patch + MFA + VPN/VPN-only), **5900 VNC**, **161/162 SNMP** (change `public`/`private` "
     "community strings!).\n\nAs an analyst: RDP/SSH brute-force alerts, SMBv1 sightings, "
     "and database ports reachable from user VLANs are daily bread.",
     ["445 SMB and 3389 RDP must never face the internet raw",
      "Databases: 1433/3306/5432 stay in private subnets",
      "SNMP defaults and SMBv1 are audit findings"],
     "beginner"),
  ],
  "firewalls-network-security": [(
    "Firewalls, zones and IDS/IPS",
    "**Packet-filtering** firewalls allow/deny by IP/port/protocol; **stateful** ones track "
    "connections so replies to outbound requests pass while unsolicited inbound drops; "
    "**NGFWs** add application awareness, TLS inspection and IPS. Design in **zones** "
    "(internet → DMZ → internal → restricted/DB) with **default-deny** between them.\n\n"
    "**IDS** detects and alerts; **IPS** also blocks — inline, so tuning matters (false "
    "positives become outages). Analyst workflow for a blocked-connection alert: who, what "
    "rule, expected or hostile, then allow-list or escalate.",
    ["Default-deny between zones; stateful > stateless",
     "IDS alerts, IPS blocks inline — tune to avoid self-DoS",
     "Read firewall denies before assuming compromise"],
    "intermediate",
  )],
  "wireshark-packets": [(
    "Packet analysis that pays off",
    "Capture with **Wireshark** (GUI) or **tcpdump** (CLI); filter with display filters: "
    "`ip.addr == 10.0.0.5`, `tcp.port == 443`, `dns`, `http.request`, `tcp.flags.syn==1`. "
    "Follow **TCP streams** to rebuild conversations. Verify the handshake (SYN → SYN-ACK → "
    "ACK) and clean teardown (FIN) vs resets (RST = refused/crashed/IPS-killed).\n\nRed "
    "flags: clear-text credentials in HTTP/FTP/Telnet, DNS to random-looking domains, "
    "beaconing (regular intervals to one host), large outbound transfers at odd hours, and "
    "ARP storms suggesting spoofing.",
    ["Filter first: ip.addr, tcp.port, dns, tcp.flags",
     "SYN without SYN-ACK = filtered or dead; RST = refused/killed",
     "Beaconing, clear-text creds and odd-hour exfil = escalate"],
    "intermediate",
  )],
}
