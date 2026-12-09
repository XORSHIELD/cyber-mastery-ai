"""Port & Protocol Mastery Academy lessons (Phase 5): L3-L5 protocols + L6 flows.

Original XORSHIELD content. Every body carries the three tab sections
(Simple / Technical / Expert explanation) rendered by LessonTabs, with RFC
references and security notes throughout.
"""
from __future__ import annotations

# slug -> [(title, body_md, key_points, level)]
LESSONS_ACADEMY: dict[str, list[tuple[str, str, list[str], str]]] = {
  "dns-dhcp-http": [(
    "HTTP in depth",
    "## Simple explanation\n\n"
    "HTTP is how your browser asks a web server for pages. Your browser sends a **request** "
    "(GET me this page), the server sends a **response** (here it is, or an error). It runs on "
    "port 80 with no encryption — like shouting your order across a crowded restaurant.\n\n"
    "## Technical explanation\n\n"
    "HTTP/1.1 (RFC 9112) is a stateless request/response protocol over TCP 80: methods "
    "(GET, POST, PUT, DELETE), status codes (2xx success, 3xx redirect, 4xx client error, "
    "5xx server error), headers (Host, Cookie, Content-Type) and bodies. HTTP/2 multiplexes "
    "streams over one connection; HTTP/3 runs over QUIC/UDP. Everything is cleartext, so "
    "credentials, cookies and content are visible on the path.\n\n"
    "## Expert explanation\n\n"
    "Attack surface: request smuggling (CL.TE/TE.CL desyncs between front/back ends), cache "
    "poisoning via unkeyed headers, verb tampering, and response-splitting where CRLF "
    "injection survives. Defensively: normalise at the edge, enforce HTTP/2+ where possible, "
    "terminate TLS 1.2+ only, and log full request lines — method anomalies and odd "
    "Transfer-Encoding pairs precede smuggling attempts.",
    ["Request/response over TCP 80, stateless and cleartext",
     "Methods, status codes, headers; HTTP/2 multiplexing, HTTP/3 over QUIC",
     "Smuggling, cache poisoning and verb tampering are the protocol-level threats"],
    "intermediate"),
    (
    "HTTPS and the TLS handshake",
    "## Simple explanation\n\n"
    "HTTPS is HTTP wrapped in encryption (port 443). Before any web content moves, your "
    "browser and the server perform a **handshake**: they agree on encryption, the server "
    "proves its identity with a **certificate**, and only then does your data flow — "
    "sealed envelope instead of postcard.\n\n"
    "## Technical explanation\n\n"
    "TLS 1.2/1.3 (RFC 8446) negotiates version and cipher suite, authenticates the server "
    "via X.509 (chain to a trusted CA, hostname match, validity window), runs a "
    "Diffie-Hellman exchange for forward-secret session keys, then encrypts HTTP with "
    "AEAD ciphers. TLS 1.3 cuts the handshake to one round trip and removes RSA key "
    "transport, static DH and legacy ciphers.\n\n"
    "## Expert explanation\n\n"
    "What to verify: HSTS with preload, certificate transparency logs, OCSP stapling, and "
    "cipher hygiene (AEAD only, no TLS 1.0/1.1, no compression). Threats: MITM via rogue CA "
    "or validation-skipping clients, downgrade (STARTTLS stripping on mail, protocol "
    "confusion on ALPN), and traffic analysis — SNI, sizes and timing leak destinations "
    "and behaviours even under encryption (ECH mitigates the first).",
    ["TLS handshake before HTTP: negotiate, authenticate, derive keys, encrypt",
     "Certificates prove identity; forward secrecy protects past traffic",
     "HSTS, CT, cipher hygiene; SNI/timing still leak metadata"],
    "intermediate"),
    (
    "DNS in depth",
    "## Simple explanation\n\n"
    "DNS turns names (example.com) into IP addresses. Your device asks a resolver, which "
    "walks from the root servers down to the site's own name server and caches the answer. "
    "Port 53, mostly UDP — the internet's phone book.\n\n"
    "## Technical explanation\n\n"
    "Recursive resolvers iterate root → TLD → authoritative (RFC 1035), honouring TTLs. "
    "Records: A/AAAA (addresses), CNAME (alias), MX (mail), TXT (SPF/DKIM/verification), "
    "NS/SOA (delegation). UDP for small answers, TCP for large ones and zone transfers "
    "(AXFR/IXFR). DNSSEC adds signed answers; DoT (853) and DoH (443) encrypt transport.\n\n"
    "## Expert explanation\n\n"
    "Detection goldmine: query logs reveal DGAs (high-entropy names), tunneling (long TXT "
    "labels, metronomic cadence), and C2 over DNS. Harden: restrict recursion/transfers, "
    "sign zones with DNSSEC, monitor response sizes and NXDOMAIN rates, and set resolver "
    "policy for DoH bypass attempts (rogue resolvers evade inspection).",
    ["Recursive resolution with caching; A, CNAME, MX, TXT, NS records",
     "UDP normally, TCP for large answers and transfers; DNSSEC signs, DoT/DoH encrypt",
     "Query logs catch DGA, tunneling and C2; restrict recursion and transfers"],
    "intermediate"),
    (
    "DHCP in depth",
    "## Simple explanation\n\n"
    "DHCP gives devices their network settings automatically: IP address, gateway, DNS. "
    "Remember **DORA**: Discover, Offer, Request, Acknowledge. Without it you would "
    "configure every phone and laptop by hand.\n\n"
    "## Technical explanation\n\n"
    "Clients broadcast DISCOVER from UDP 68; servers answer from UDP 67 with OFFERs "
    "(RFC 2131); the client REQUESTs one and receives ACK with address, mask, gateway, "
    "DNS, lease time and options (NTP, WPAD, routes). Renewal at 50% (T1) and 87.5% "
    "(T2) of lease; DHCPv6 uses ports 546/547 with Solicit/Advertise/Request/Reply.\n\n"
    "## Expert explanation\n\n"
    "No authentication by default: rogue servers deal malicious gateways/DNS, and "
    "starvation attacks exhaust pools. Defend with DHCP snooping (trust only uplinks), "
    "dynamic ARP inspection, pool-exhaustion alerting, and NAC/802.1X so rogues never "
    "join. Forensics: lease logs map IP↔MAC↔hostname over time — correlate before DHCP "
    "reassigns the evidence away.",
    ["DORA assigns address, gateway, DNS and options automatically",
     "UDP 67 server / 68 client; renewals at T1/T2; v6 uses 546/547",
     "Rogue servers and starvation are the threats; snooping + NAC are the fix"],
    "beginner"),
    (
    "SMTP in depth",
    "## Simple explanation\n\n"
    "SMTP moves email between servers (port 25) and accepts your outgoing mail "
    "(ports 587/465). It was built when the internet was trusting, so spam and "
    "forgery protections (SPF, DKIM, DMARC) were bolted on later.\n\n"
    "## Technical explanation\n\n"
    "Envelope dialogue (RFC 5321): EHLO, MAIL FROM, RCPT TO, DATA, QUIT. Port 25 "
    "relays server-to-server; 587 submits with STARTTLS + AUTH; 465 wraps everything "
    "in implicit TLS. Authentication stack: SPF (sending-IP authorised), DKIM "
    "(cryptographic body/header signature), DMARC (policy + reporting, up to reject).\n\n"
    "## Expert explanation\n\n"
    "Hunt the spoofing gap: envelope-From vs header-From vs Reply-To mismatches, "
    "STARTTLS downgrade (strip attacks), and open relays. Operate: submission-only "
    "587 with MFA/OAuth2, rate limits, DMARC reject with aggregate-report review, "
    "BIMI only after enforcement. Incident tell: impossible-travel 587 auth followed "
    "by bulk sends equals account takeover.",
    ["Ports 25 relay, 587 submit, 465 implicit TLS; envelope vs header matters",
     "SPF + DKIM + DMARC authenticate senders; enforce DMARC reject",
     "Watch STARTTLS downgrades, open relays and takeover-to-spam patterns"],
    "intermediate"),
    (
    "POP3 and IMAP compared",
    "## Simple explanation\n\n"
    "Both fetch your email, but differently: **POP3** downloads mail to one device "
    "(post office handing you the letters), while **IMAP** keeps everything on the "
    "server and syncs all devices (reading in the library). Use the encrypted versions: "
    "995 and 993.\n\n"
    "## Technical explanation\n\n"
    "POP3 (RFC 1939, port 110/995): USER/PASS, LIST, RETR, DELE — device-side state, "
    "single-client friendly. IMAP (RFC 9051, port 143/993): LOGIN, SELECT, FETCH, "
    "STORE, IDLE — server-side folders, flags, server search, multi-device sync. "
    "STARTTLS upgrades both; implicit-TLS ports skip negotiation.\n\n"
    "## Expert explanation\n\n"
    "Post-compromise, IMAP is the persistence layer: attackers add forwarding rules, "
    "OAuth grants and app passwords. Defend with modern auth + MFA, Conditional "
    "Access, alerts on new inbox rules and impossible travel, and mailbox audit "
    "logging. POP3's risk is data sprawl — years of mail on unmanaged endpoints — "
    "so prefer IMAP with device compliance policies.",
    ["POP3 downloads to one device; IMAP syncs server-side everywhere",
     "Encrypt always: 995/993 or STARTTLS; MFA on every mailbox",
     "Inbox rules and OAuth grants are post-compromise persistence — monitor them"],
    "beginner"),
    (
    "WebSocket and REST APIs",
    "## Simple explanation\n\n"
    "**REST APIs** are websites for programs: your app sends HTTP requests and gets "
    "structured data (usually JSON) back. **WebSocket** upgrades one HTTP connection "
    "into a permanent two-way channel for live updates like chats and dashboards.\n\n"
    "## Technical explanation\n\n"
    "REST (over HTTP/S): resources at URLs, verbs as actions, status codes as results, "
    "auth via API keys, OAuth2 bearers or mTLS; idempotency keys make retries safe. "
    "WebSocket (RFC 6455): HTTP Upgrade handshake (101 Switching Protocols), then "
    "framed bidirectional messages with masking client→server; wss:// is TLS-wrapped.\n\n"
    "## Expert explanation\n\n"
    "API threats top OWASP API Top 10: broken object-level authorisation (BOLA/IDOR), "
    "excessive data exposure, mass assignment, and missing rate limits. WebSocket "
    "issues: missing origin validation (cross-site hijack), unauthenticated "
    "subscriptions, and re-auth gaps on long-lived sockets. Log API identity per "
    "request, validate every object reference server-side, and expire tokens early.",
    ["REST: HTTP verbs on resource URLs with token auth; WebSocket: live two-way frames",
     "BOLA, mass assignment and missing limits top API threats",
     "Validate origin on sockets, authorise every object, expire tokens"],
    "intermediate"),
  ],
  "network-ports-protocols": [(
    "FTP, SFTP and FTPS compared",
    "## Simple explanation\n\n"
    "All three move files, but only two are safe. **FTP** (21) sends everything — "
    "passwords included — in cleartext. **FTPS** is FTP with TLS added. **SFTP** is "
    "completely different: file transfer inside an encrypted SSH session (port 22). "
    "New deployments should use SFTP.\n\n"
    "## Technical explanation\n\n"
    "FTP (RFC 959): dual channels — control on TCP 21 plus data (active from server "
    "port 20, or passive to server high ports). FTPS (RFC 4217): same, wrapped in "
    "TLS via AUTH TLS (explicit) or port 990 (implicit legacy). SFTP: an SSH "
    "subsystem — single multiplexed connection, public-key auth, no separate data "
    "ports, firewall-friendly.\n\n"
    "## Expert explanation\n\n"
    "FTP's sins: credential sniffing, bounce attacks (PORT to third parties), and "
    "NAT/firewall pain from dynamic data ports. FTPS keeps the dual-channel "
    "complexity plus certificate management. Migrating: SFTP with key-only auth, "
    "chrooted directories, and per-key forced commands; log SFTP subsystem usage "
    "separately from interactive SSH to spot exfiltration-shaped transfers.",
    ["FTP cleartext on 21; FTPS adds TLS; SFTP is SSH-based on 22",
     "FTP's two channels complicate firewalls; SFTP multiplexes one connection",
     "Key-only SFTP with chroot beats both; monitor subsystem transfers"],
    "intermediate"),
    (
    "SSH and Telnet",
    "## Simple explanation\n\n"
    "Both give remote terminal access, but **Telnet** (23) sends every keystroke and "
    "password in cleartext, while **SSH** (22) encrypts everything and verifies the "
    "server's identity. Telnet on a modern network is an incident; SSH is daily life.\n\n"
    "## Technical explanation\n\n"
    "SSH (RFC 4253): TCP handshake, version banner, Diffie-Hellman key exchange, "
    "server host-key verification, then client auth (password, public key, "
    "certificate) inside the encrypted channel; multiplexes shell, SFTP, and port "
    "forwarding. Telnet (RFC 854): raw bidirectional byte stream with in-band "
    "option negotiation (NAWS, terminal type) and zero cryptography.\n\n"
    "## Expert explanation\n\n"
    "SSH hardening: key-only (preferably CA-signed certificates with short "
    "lifetimes), no root login, no password auth, fail2ban/rate limits, and "
    "audited port-forwarding (attackers love -R). Host-key verification failures "
    "mean MITM until proven otherwise. Telnet remnants hide in OT/legacy kit: "
    "tunnel through SSH/VPN on isolated VLANs with full session logging, and diary "
    "the replacement.",
    ["SSH encrypts and authenticates; Telnet sends everything in cleartext",
     "Keys beat passwords; host-key warnings mean possible MITM",
     "Tunnel legacy Telnet; audit SSH forwarding as an exfil path"],
    "intermediate"),
    (
    "SNMP in depth",
    "## Simple explanation\n\n"
    "SNMP lets monitoring tools ask network devices how they are: traffic counters, "
    "temperatures, uptime. Devices also push urgent alerts (**traps**). Old versions "
    "use a shared password (**community string**) sent in cleartext — often still "
    "'public'.\n\n"
    "## Technical explanation\n\n"
    "Manager↔agent over UDP 161 (polling) and 162 (traps): GET/GETNEXT/GETBULK walk "
    "the OID MIB tree; SET writes config. v1/v2c: community-string auth, no "
    "encryption. v3 (RFC 3414): USM users with auth (SHA) and privacy/AES "
    "(authPriv), views limiting visible subtrees, INFORMs adding delivery "
    "confirmation.\n\n"
    "## Expert explanation\n\n"
    "v1/v2c exposure hands attackers topology (ARP tables, routes, neighbours) and "
    "sometimes write access; SNMP also amplifies DDoS reflection. Migrate to v3 "
    "authPriv with unique per-device credentials, ACL managers, disable SET where "
    "unused, and alert on trap storms AND trap silence. Hunt: OID walks from "
    "non-management hosts equal recon.",
    ["Polling on 161, traps on 162; MIB OIDs name every metric",
     "v1/v2c strings are cleartext passwords; v3 adds auth + encryption",
     "Default strings leak topology; restrict managers and alert on anomalies"],
    "intermediate"),
    (
    "LDAP in depth",
    "## Simple explanation\n\n"
    "LDAP is how programs ask a directory (like Active Directory) about users and "
    "groups: 'find everyone in Finance'. Port 389 is cleartext; port 636 (LDAPS) "
    "encrypts it. Every login check and address-book lookup may be LDAP underneath.\n\n"
    "## Technical explanation\n\n"
    "Clients BIND (anonymous, simple, SASL/GSSAPI) then SEARCH a base DN with "
    "filters (RFC 4511), receiving entries with attribute sets; paged results and "
    "referrals scale large directories. AD exposes LDAP on 389/636 plus Global "
    "Catalog on 3268/3269. StartTLS upgrades 389; LDAPS negotiates TLS implicitly.\n\n"
    "## Expert explanation\n\n"
    "Attackers live here: anonymous binds enumerate users/groups for password "
    "spraying, LDAP injection bends app queries, and unconstrained attributes leak "
    "secrets (script paths, SPNs for Kerberoasting). Harden: require LDAPS, disable "
    "anon bind, scrub secrets from readable attributes, and baseline search volume — "
    "a service account dumping 40k objects is compromise or rogue sync.",
    ["Directory queries over 389, encrypted on 636; AD adds Global Catalog",
     "Binds authenticate; filters select; attributes carry the data",
     "Enumeration and injection are the threats; LDAPS + ACLs + baselines fix them"],
    "intermediate"),
    (
    "SMB in depth",
    "## Simple explanation\n\n"
    "SMB is Windows file sharing: mapped drives, shared folders, printers. Modern "
    "SMB runs directly on port 445; older setups also use NetBIOS ports 137–139. "
    "It also carries logons and management traffic, which is why ransomware loves it.\n\n"
    "## Technical explanation\n\n"
    "Dialect negotiation (CIFS → SMB1 → 2.x → 3.x), authentication (NTLM/Kerberos), "
    "tree connect to shares, then file operations. SMB 3 adds encryption, signing, "
    "multichannel and RDMA. Signing binds messages to the session (relay defence); "
    "encryption protects data in flight. NetBIOS-over-TCP (139) is the legacy "
    "transport; 445 is direct TCP.\n\n"
    "## Expert explanation\n\n"
    "Lateral-movement highway: EternalBlue-class RCE, NTLM relay to unsigned hosts, "
    "share scraping, and coercion (PetitPotam-style forced auth). Baseline: disable "
    "SMBv1 fleet-wide, require signing, enable AES-128-GCM encryption, least-privilege "
    "shares, block 445/139 at every boundary. Hunt: workstation→workstation 445 at "
    "odd hours, null sessions, and mass share enumeration.",
    ["File sharing and RPC transport on 445 (plus legacy 137–139)",
     "SMB 3 brings encryption and signing; v1 must die everywhere",
     "Relay, coercion and share scraping drive lateral movement — sign and segment"],
    "intermediate"),
    (
    "RDP in depth",
    "## Simple explanation\n\n"
    "RDP (3389) shows you a Windows desktop from anywhere — your keyboard and mouse "
    "drive a distant machine. It is also the top ransomware doorway when exposed to "
    "the internet: attackers guess passwords around the clock.\n\n"
    "## Technical explanation\n\n"
    "Connection sequence: X.224 negotiation, optional TLS + Network Level "
    "Authentication (credential check before session creation), capability "
    "exchange, then encrypted input/output channels (graphics, clipboard, drive "
    "and printer redirection). UDP supplements graphics transport; RD Gateway "
    "tunnels RDP over HTTPS for safe remote access.\n\n"
    "## Expert explanation\n\n"
    "Exposed RDP with weak creds is breach-on-a-timer; add BlueKeep-class RCE "
    "history and session hijacking. Standard: VPN or RD Gateway + MFA, NLA "
    "enforced, lockout policies, patched within days, and alerting on external "
    "attempts and impossible-travel successes. Redirection (drives/clipboard) is "
    "an exfil channel — disable what the role doesn't need.",
    ["Graphical Windows sessions on 3389 with TLS + NLA",
     "Never internet-facing: gateway + VPN + MFA, patched fast",
     "Brute force and redirection abuse are the live threats — alert on both"],
    "intermediate"),
    (
    "SIP in depth",
    "## Simple explanation\n\n"
    "SIP sets up internet phone calls: it dials, rings, connects and hangs up. The "
    "voice itself travels separately. Weak SIP passwords let criminals route expensive "
    "international calls through your phone system (toll fraud).\n\n"
    "## Technical explanation\n\n"
    "Text-based signalling (RFC 3261) over UDP/TCP 5060 (SIPS/TLS on 5061): "
    "REGISTER binds user→contact, INVITE/200 OK/ACK establish dialogs with SDP "
    "negotiating RTP media streams, BYE terminates. Digest auth challenges "
    "requests; RTP carries media (SRTP encrypts it). Trunks connect PBXs to ITSPs.\n\n"
    "## Expert explanation\n\n"
    "Toll fraud follows REGISTER brute force within hours; also: unauthenticated "
    "INVITE acceptance, OPTIONS/REGISTER enumeration, and RTP interception without "
    "SRTP. Lock down: strong unique SIP secrets, fail2ban/geo limits, SIPS+SRTP, "
    "trunk allowlists with destination caps and spend alerts. Hunt: REGISTER storms "
    "and premium-number INVITEs from odd hours.",
    ["Call signalling on 5060; RTP carries voice separately",
     "REGISTER brute force leads to toll fraud within hours",
     "Strong secrets, SIPS/SRTP, destination caps and spend alerts"],
    "advanced"),
    (
    "MQTT and AMQP",
    "## Simple explanation\n\n"
    "Both move messages between programs. **MQTT** is tiny and simple — built for "
    "sensors and IoT phoning home. **AMQP** (RabbitMQ) is the heavyweight: queues, "
    "routing rules and delivery guarantees for business systems.\n\n"
    "## Technical explanation\n\n"
    "MQTT (port 1883, TLS 8883): brokered pub/sub with topics, QoS 0/1/2 "
    "(at-most/at-least/exactly-once), retained messages and last-will. AMQP 0-9-1 "
    "(port 5672, TLS 5671): connections→channels, exchanges bind queues by routing "
    "keys, acknowledgements, persistence, transactions. Both default historically "
    "to weak or no auth.\n\n"
    "## Expert explanation\n\n"
    "Brokers aggregate an estate's secrets: telemetry, orders, tokens. Threats: "
    "anonymous listeners (Shodan-indexable), default guest/guest, cleartext "
    "payloads, wildcard subscriptions siphoning everything. Secure: mutual TLS or "
    "strong unique creds per client, least-privilege topic/vhost ACLs, TLS-only "
    "listeners, and firewall brokers to app subnets. Audit who subscribes to '#'.\n\n"
    "Interview corner: QoS 2 exactly-once needs a 4-way handshake (PUBLISH→PUBREC→"
    "PUBREL→PUBCOMP) — know it cold.",
    ["MQTT: lightweight IoT pub/sub; AMQP: enterprise queues with routing",
     "Anonymous listeners and default creds are endemic — close them",
     "Per-client creds, TLS, tight topic ACLs; watch wildcard subscribers"],
    "advanced"),
    (
    "NTP in depth",
    "## Simple explanation\n\n"
    "NTP keeps every clock correct (port 123). Accurate time underpins log "
    "correlation, certificate validity, Kerberos tickets and two-factor codes — "
    "wrong time breaks security silently.\n\n"
    "## Technical explanation\n\n"
    "Hierarchical strata (0: reference clocks → 1: servers → clients), UDP 123, "
    "offset/delay/jitter math selecting truechimers (RFC 5905). Symmetric, client/"
    "server and broadcast modes; NTS (RFC 8915) adds TLS-based authentication; "
    "chrony/ntpd discipline the local clock.\n\n"
    "## Expert explanation\n\n"
    "Threats: unauthenticated time-shifting (breaking Kerberos, TOTP, cert "
    "validation), NTP amplification DDoS (monlist-era), and stratum-1 "
    "impersonation. Operate: internal stratum hierarchy from diverse upstreams, "
    "NTS where supported, restrict queries (noquery) on public faces, and alert "
    "on clock jumps — a 5-minute skew during an incident window is attacker "
    "action until proven otherwise.",
    ["Time sync on UDP 123 underpins logs, certs, Kerberos and TOTP",
     "Stratum hierarchy with NTS authentication where possible",
     "Time-shifting and amplification are the threats; alert on clock jumps"],
    "beginner"),
  ],
  "tcp-udp": [(
    "TCP in depth",
    "## Simple explanation\n\n"
    "TCP is the reliable delivery service: it numbers every chunk of data, confirms "
    "receipt, and resends anything lost. Web pages, email and file transfers all ride "
    "TCP because they must arrive complete and in order.\n\n"
    "## Technical explanation\n\n"
    "Connection-oriented (RFC 9293): SYN → SYN-ACK → ACK opens; sequence and "
    "acknowledgement numbers track bytes; sliding window paces flow; cumulative ACKs "
    "plus retransmission timers repair loss; FIN exchange or RST closes. Flags: SYN, "
    "ACK, FIN, RST, PSH, URG, plus ECN bits. Congestion control (slow start, AIMD) "
    "adapts to network capacity.\n\n"
    "## Expert explanation\n\n"
    "Read captures by the numbers: duplicate ACKs + retransmissions mean loss; "
    "shrinking windows mean receiver pressure; RST storms mean filtering or "
    "killed sessions. Security: SYN floods exhaust backlog (SYN cookies mitigate), "
    "sequence prediction enables blind injection/spoofing, and FIN/RST games evade "
    "stateless filters. Baseline retransmission rates per path — deviations precede "
    "both outages and exfiltration-shaped flows.",
    ["Reliable, ordered, connection-oriented byte streams",
     "Handshake, sequence/ack numbers, windowing, retransmission, flags",
     "Floods, prediction and RST abuse are the threats; cookies + baselines help"],
    "intermediate"),
    (
    "UDP in depth",
    "## Simple explanation\n\n"
    "UDP is the fast, forgetful courier: it fires packets off with no handshake, no "
    "tracking and no resends. Perfect for live video, gaming and DNS — where a late "
    "packet is worse than a lost one.\n\n"
    "## Technical explanation\n\n"
    "Connectionless datagrams (RFC 768): 8-byte header (source/dest ports, length, "
    "checksum) and nothing else — no ordering, reliability or flow control. "
    "Applications add what they need (QUIC layers streams, ACKs and TLS onto UDP). "
    "Checksum covers a pseudo-header with IPs; IPv4 allows zero-checksum.\n\n"
    "## Expert explanation\n\n"
    "No handshake means spoofable source addresses: UDP underpins reflection DDoS "
    "(DNS, NTP, memcached, CLDAP). Firewalls must fake 'connections' via timeout "
    "state tables. Hunt: UDP to unusual ports with symmetric sizes (tunnels/C2), "
    "and services answering the world that should be LAN-only. Design: if data "
    "must arrive intact, build reliability atop UDP or just use TCP.",
    ["Connectionless, unordered, best-effort datagrams with a tiny header",
     "Speed for voice/video/DNS; apps add reliability when needed (QUIC)",
     "Spoofable sources drive reflection DDoS; state-table tracking required"],
    "beginner"),
    (
    "TCP versus UDP: choosing well",
    "## Simple explanation\n\n"
    "**TCP** = registered post: guaranteed, ordered, slower to start. **UDP** = "
    "shouting across the room: instant, but nobody confirms they heard. Files and "
    "web pages need TCP; live calls and games prefer UDP.\n\n"
    "## Technical explanation\n\n"
    "Compare: connection setup (TCP handshake vs none), reliability (ACKs + "
    "retransmission vs none), ordering (sequence numbers vs app-level), flow and "
    "congestion control (window/AIMD vs none), header cost (20+ vs 8 bytes), "
    "NAT/firewall handling (clear state vs timeout heuristics). Hybrids (QUIC, "
    "custom game protocols) mix UDP transport with app reliability.\n\n"
    "## Expert explanation\n\n"
    "Exam/interview traps: UDP is NOT always faster (lossy paths make TCP's "
    "recovery win for bulk data); TCP head-of-line blocking hurts multiplexed "
    "streams (HTTP/2's flaw, QUIC's fix); and 'UDP hole punching' keeps P2P "
    "working through NAT. Security lens: TCP gives defenders sequence state to "
    "validate; UDP gives attackers spoofing room — log both, trust neither.",
    ["TCP: reliable ordered streams; UDP: fast best-effort datagrams",
     "Handshake, ACKs, windowing vs 8-byte header and no guarantees",
     "Match transport to need; QUIC blends both; spoofing favours UDP"],
    "intermediate"),
  ],
  "ip-subnetting": [(
    "IPv4 in depth",
    "## Simple explanation\n\n"
    "IPv4 addresses (like 192.168.1.10) identify every device, and the subnet mask "
    "decides which part names the network versus the device. With only ~4 billion "
    "addresses, tricks like NAT stretch the supply.\n\n"
    "## Technical explanation\n\n"
    "32-bit addresses with CIDR prefixes (RFC 4632): /24 = 254 hosts, /16 = 65k. "
    "Header: version, IHL, DSCP, TTL, protocol, checksums, source/dest. Special "
    "ranges: 10/8, 172.16/12, 192.168/16 (private, RFC 1918), 127/8 (loopback), "
    "169.254/16 (link-local), 224/4 (multicast). NAT/PAT multiplexes privates "
    "behind publics.\n\n"
    "## Expert explanation\n\n"
    "Subnet math must be instant: given 10.20.5.77/21, know network (.0.0), "
    "broadcast (.7.255) and range. Security: NAT is not a firewall (stateful "
    "filtering is), overlapping RFC 1918 space breaks VPN mergers, and TTL games "
    "(traceroute, firewall evasion via tiny fragments/TTL) abuse the header. "
    "Audit for routable privates leaking past the edge.",
    ["32-bit addresses + CIDR masks define network versus host",
     "Private, loopback, link-local and multicast ranges by heart",
     "NAT hides but doesn't secure; overlapping space breaks mergers"],
    "intermediate"),
    (
    "IPv6 in depth",
    "## Simple explanation\n\n"
    "IPv6 is the bigger address system: 128-bit addresses (like 2001:db8::1) with "
    "enough space for every grain of sand to have its own internet. Devices can "
    "configure themselves, and NAT mostly goes away.\n\n"
    "## Technical explanation\n\n"
    "128-bit hex with :: compression (RFC 8200): /64 standard subnets, link-local "
    "fe80::/10, ULA fc00::/7, multicast ff00::/8. SLAAC + NDP (router/stateless "
    "addressing, neighbour discovery replacing ARP), extension-header chaining, "
    "IPsec originally mandatory-to-implement. Dual-stack runs v4+v6 in parallel.\n\n"
    "## Expert explanation\n\n"
    "Shadow-IPv6 risk: hosts tunnel (Teredo, 6to4) or auto-configure v6 paths that "
    "bypass v4-only firewalls and monitoring. RA spoofing (rogue router "
    "advertisements) redirects hosts — deploy RA Guard. Hunt: v6 traffic on "
    "'v4-only' segments, extension-header evasion chains, and privacy-extension "
    "addresses complicating attribution. Firewall v6 explicitly; 'we don't use it' "
    "is how breaches hide.",
    ["128-bit space, /64 subnets, SLAAC autoconfiguration, no NAT needed",
     "NDP replaces ARP; link-local, ULA and multicast scopes",
     "Shadow v6 bypasses v4 controls — firewall and monitor it explicitly"],
    "advanced"),
  ],
  "tcpip-model": [(
    "ICMP in depth",
    "## Simple explanation\n\n"
    "ICMP is the network's error and status messenger: ping (are you there?) and "
    "traceroute (which path?) both use it. It carries control messages, not user "
    "data — though attackers smuggle data through it anyway.\n\n"
    "## Technical explanation\n\n"
    "IP protocol 1 (RFC 792): Echo Request/Reply (8/0), Destination Unreachable "
    "(3, with codes incl. port-unreachable driving traceroute), Time Exceeded "
    "(11), Redirect (5). ICMPv6 (RFC 4443) is load-bearing: NDP, router "
    "advertisements, path-MTU discovery all depend on it.\n\n"
    "## Expert explanation\n\n"
    "Blocking all ICMP breaks PMTUD and IPv6 — filter selectively instead "
    "(allow needed types from sane sources). Threats: tunneling (ping payloads "
    "carrying C2 — Loki-style), Smurf-era amplification (mostly dead via "
    "no-directed-broadcast), and reconnaissance sweeps. Hunt: oversized echo "
    "payloads, ICMP to non-existent hosts (sweep), and type/code mixes no "
    "legitimate stack emits.",
    ["Control messages: echo, unreachable, time-exceeded; v6 adds NDP",
     "Ping and traceroute are ICMP applications, not separate protocols",
     "Tunneling and sweeps abuse it — filter types, never blanket-block"],
    "intermediate"),
    (
    "ARP in depth",
    "## Simple explanation\n\n"
    "ARP answers one question on local networks: 'who has this IP? Tell me your "
    "hardware (MAC) address.' It totally trusts every answer — which is exactly "
    "why attackers lie to it (ARP spoofing) to intercept traffic.\n\n"
    "## Technical explanation\n\n"
    "Broadcast 'who-has' queries, unicast replies populating the ARP cache "
    "(RFC 826); entries age out in minutes. Gratuitous ARP announces/updates "
    "mappings (failover, IP-conflict detection). No authentication, no "
    "integrity — first/strongest answer wins. IPv6 replaces it with NDP + "
    "SEND/Cryptographically Generated Addresses as options.\n\n"
    "## Expert explanation\n\n"
    "ARP spoofing/poisoning enables LAN MITM (credential capture, session "
    "hijack, SSL-strip setups). Defend: Dynamic ARP Inspection on switches "
    "(DHCP-snooping binding table as truth), static entries for gateways on "
    "critical hosts, 802.1X to keep attackers off the wire. Hunt: gratuitous "
    "ARP storms, MAC flapping to one port, and gateway MACs that change.",
    ["IP-to-MAC resolution via trusted broadcast — no authentication",
     "Poisoning enables LAN MITM; gratuitous ARP announces changes",
     "DAI + snooping + 802.1X defend; watch gateway MAC changes"],
    "intermediate"),
    (
    "GRE, IPsec, ESP and AH",
    "## Simple explanation\n\n"
    "**GRE** wraps one network's packets inside another's — a simple tunnel with no "
    "encryption. **IPsec** is the encrypted-VPN toolkit: **ESP** encrypts the data, "
    "**AH** only proves it wasn't tampered with (rarely used alone today).\n\n"
    "## Technical explanation\n\n"
    "GRE (IP protocol 47, RFC 2784): encapsulation with optional key/sequence — "
    "tunnels anything over IP, commonly inside IPsec for encryption. IPsec: IKE "
    "(UDP 500/4500) negotiates SAs; ESP (protocol 50) gives "
    "confidentiality+integrity in transport or tunnel mode; AH (protocol 51) gives "
    "integrity-only and breaks under NAT. Tunnel mode (gateway-to-gateway) vs "
    "transport mode (host-to-host).\n\n"
    "## Expert explanation\n\n"
    "Design calls: ESP-tunnel is the default answer; AH dies on NAT and adds "
    "nothing ESP-with-integrity lacks. VPN pitfalls: IKEv1 aggressive mode, weak "
    "PSKs and DH groups, split-tunnel leakage, and dead-peer detection gaps "
    "leaving zombie SAs. Hunt: GRE to unknown endpoints (covert tunnels), IKE "
    "from unexpected geos, and ESP volume that dwarfs the site's headcount.",
    ["GRE tunnels without encryption; IPsec adds ESP encryption via IKE",
     "ESP-tunnel is the standard; AH rarely used; NAT-T uses UDP 4500",
     "Weak IKE, split tunnels and zombie SAs are the live risks"],
    "advanced"),
    (
    "IGMP and multicast",
    "## Simple explanation\n\n"
    "Multicast sends one stream to many receivers at once (TV-style) instead of a "
    "copy each. **IGMP** is how devices tell their router 'I want that channel' or "
    "'I'm leaving'. IPTV and stock feeds depend on it.\n\n"
    "## Technical explanation\n\n"
    "IPv4 multicast 224.0.0.0/4; hosts join groups via IGMP Membership Reports "
    "(v2/v3 with source filtering, RFC 3376); routers run PIM to build "
    "distribution trees; IGMP snooping constrains L2 flooding. IPv6 uses MLD "
    "over ICMPv6. mDNS/Bonjour rides link-local multicast.\n\n"
    "## Expert explanation\n\n"
    "Risks: multicast as a discovery oracle (mDNS/SSDP enumerate devices), IGMP "
    "spoofing joining sensitive feeds, and storms from broken snooping. Segment: "
    "filter multicast at trust boundaries, enable snooping + querier, and treat "
    "link-local discovery protocols as untrusted input. Forensics: group "
    "memberships reveal which hosts consumed which feeds and when.",
    ["One-to-many delivery; IGMP joins/leaves groups; PIM routes between",
     "Snooping limits LAN flooding; v6 uses MLD",
     "Discovery leakage and spoofed joins are the risks — filter at boundaries"],
    "advanced"),
  ],
  "encryption-crypto": [(
    "TLS in depth",
    "## Simple explanation\n\n"
    "TLS is the encryption behind the padlock: it scrambles web, mail and app "
    "traffic so eavesdroppers see only noise, and it proves the server is who it "
    "claims to be. Version 1.3 is current; anything older is legacy.\n\n"
    "## Technical explanation\n\n"
    "Handshake (RFC 8446): ClientHello (versions, ciphers, key share) → "
    "ServerHello + certificate + Finished; Diffie-Hellman derives ephemeral "
    "keys (forward secrecy); AEAD (AES-GCM, ChaCha20-Poly1305) encrypts records. "
    "Certificates chain to trusted CAs with hostname (SAN) and validity checks; "
    "session resumption (tickets/PSKs) skips full handshakes.\n\n"
    "## Expert explanation\n\n"
    "Operate: TLS 1.2+ with AEAD-only suites, HSTS + preload, CT monitoring for "
    "rogue certs, OCSP stapling, and private-key hygiene (HSM, rotation). Failure "
    "modes: validation-skipping clients (mobile/embedded), SNI-based blocking or "
    "routing leaks (ECH helps), and middlebox TLS interception breaking pinning "
    "and hiding attacks. Debug with openssl s_client and ssllabs-style grading — "
    "never by disabling verification 'temporarily'.",
    ["Handshake negotiates ciphers, authenticates via certificates, derives keys",
     "Forward secrecy + AEAD; 1.3 removes legacy key transport and ciphers",
     "HSTS, CT, key hygiene; never ship with validation disabled"],
    "intermediate"),
    (
    "SSL and why it is dead",
    "## Simple explanation\n\n"
    "SSL was TLS's ancestor — same padlock idea, but riddled with flaws that let "
    "attackers decrypt traffic. It was officially retired in 2015. Anyone saying "
    "'SSL' today usually means TLS; anything actually running SSL must go.\n\n"
    "## Technical explanation\n\n"
    "SSL 2.0/3.0 (1990s) fell to POODLE (padding oracle), DROWN (cross-protocol "
    "RSA decryption via lingering SSLv2), and weak export ciphers/MAC-then-encrypt "
    "design (RFC 7568 prohibits SSLv3; RFC 8996 deprecates TLS 1.0/1.1). TLS 1.0 "
    "was 'SSL 3.1' in all but name and shares design debt — also deprecated.\n\n"
    "## Expert explanation\n\n"
    "Audit reality: 'SSL' lingers in load-balancer defaults, legacy payment "
    "terminals, OT kit and compliance checkboxes ('SSL certificate' shelfware). "
    "Kill it: scan for SSLv2/v3 + TLS 1.0/1.1 acceptance (ssl-enum-ciphers), fail "
    "closed on old clients, and fix the business process that kept them. Exam "
    "line: SSL is deprecated, TLS 1.2 is the floor, 1.3 is the target.",
    ["SSL 2.0/3.0 killed by POODLE, DROWN and weak design — retired 2015",
     "TLS 1.0/1.1 also deprecated; 1.2 floor, 1.3 target",
     "Scan for legacy acceptance and fail closed on old clients"],
    "beginner"),
  ],
  "auth-authz": [(
    "Kerberos in depth",
    "## Simple explanation\n\n"
    "Kerberos is Windows domain login magic: you authenticate once, get invisible "
    "**tickets**, and every file share and app accepts them without asking your "
    "password again. Port 88 on domain controllers runs the ticket office (KDC).\n\n"
    "## Technical explanation\n\n"
    "Three exchanges (RFC 4120): AS — client proves identity, gets a TGT; TGS — "
    "TGT swapped for service tickets naming SPNs; AP — service ticket presented "
    "to the resource. Tickets embed PAC privilege data, lifetimes (~10h) and "
    "renewal limits; AES encryption, UDP or TCP on 88. Clocks must agree "
    "(5-minute skew tolerance).\n\n"
    "## Expert explanation\n\n"
    "The crown jewels: Golden Ticket (forged TGT with krbtgt hash = domain "
    "forever), Silver Ticket (forged service ticket, stealthier), Kerberoasting "
    "(offline-crackable service tickets — any user can request), AS-REP roasting "
    "(no-preauth accounts). Defend: gMSA + long random service passwords, AES "
    "only, tiered admins, krbtgt double-rotation after compromise, and hunt TGS "
    "bursts + RC4 + odd SPNs.",
    ["Single sign-on via TGT and service tickets from the KDC on port 88",
     "AS/TGS/AP exchanges; PAC carries privileges; clocks must sync",
     "Golden/Silver tickets and Kerberoasting are the domain killers — AES + gMSA"],
    "advanced"),
    (
    "RADIUS and TACACS+",
    "## Simple explanation\n\n"
    "Both check logins centrally, for different jobs. **RADIUS** (Wi-Fi, VPN) "
    "answers 'can this user connect?' **TACACS+** (routers, switches) answers "
    "'can this admin run this command?' — and logs every command they type.\n\n"
    "## Technical explanation\n\n"
    "RADIUS (UDP 1812/1813, RFC 2865): Access-Request/Accept/Reject/Challenge "
    "with attribute-value pairs; password obfuscated with the shared secret "
    "(not encrypted); EAP methods (PEAP, TTLS, TLS) ride inside for 802.1X. "
    "TACACS+ (TCP 49): separates authentication, per-command authorisation and "
    "accounting; full-payload obfuscation with the secret.\n\n"
    "## Expert explanation\n\n"
    "RADIUS weaknesses: PAP inner methods, weak secrets, no transport encryption "
    "without RadSec/TLS. TACACS+ weaknesses: secret sprawl across devices, "
    "over-broad command sets, single point of failure. Standard: EAP-TLS for "
    "Wi-Fi, RadSec between NAS and server, TACACS+ command accounting shipped to "
    "SIEM, and break-glass local accounts in sealed envelopes for outages.",
    ["RADIUS: network access decisions; TACACS+: device command control",
     "Shared secrets obfuscate — RadSec/TLS truly encrypts",
     "EAP-TLS + per-command accounting + break-glass locals"],
    "advanced"),
    (
    "OAuth 2.0, OpenID Connect and SAML",
    "## Simple explanation\n\n"
    "'Log in with Google' is **OAuth 2.0 + OpenID Connect**: the app never sees "
    "your password — Google verifies you and hands the app a limited **token**. "
    "**SAML** is the older enterprise version of the same idea for corporate SSO.\n\n"
    "## Technical explanation\n\n"
    "OAuth 2.0 (RFC 6749/6750): authorization-code flow (+ PKCE for public "
    "clients) issues access tokens (short-lived) and refresh tokens; scopes "
    "limit power; bearer tokens ride Authorization headers. OIDC (built on "
    "OAuth2): adds ID tokens (JWT with sub/iss/aud/exp) from userinfo; discovery "
    "via .well-known/openid-configuration. SAML 2.0: XML assertions, SP/IdP "
    "roles, bindings (Redirect/POST), signatures over assertions.\n\n"
    "## Expert explanation\n\n"
    "Token theft is the game: leaked bearers, over-scoped grants, consent "
    "phishing ('allow this app to read all mail'), Golden SAML (forged "
    "assertions with stolen IdP keys). Harden: PKCE everywhere, short token "
    "lifetimes + rotation, exact redirect-URI matching, audience/issuer checks, "
    "and Conditional Access on the IdP. Audit OAuth grants like admin accounts — "
    "attackers now consent-phish instead of password-spraying.",
    ["Delegated auth: apps get tokens, never passwords; OIDC adds identity",
     "Code+PKCE flow, short-lived bearers, strict redirect matching",
     "Consent phishing and Golden SAML are the modern SSO attacks"],
    "advanced"),
    (
    "EAP, WPA2 and WPA3",
    "## Simple explanation\n\n"
    "Wi-Fi security comes in two flavours: **Personal** (one shared password) and "
    "**Enterprise** (every user logs in individually). WPA3 is the modern "
    "standard; WPA2 with a weak password falls to offline guessing.\n\n"
    "## Technical explanation\n\n"
    "WPA2-Personal: PSK → 4-way handshake derives PTK for AES-CCMP; capture the "
    "handshake and the PSK cracks offline. WPA2-Enterprise: 802.1X + EAP "
    "(PEAP/TTLS/TLS) against RADIUS, per-user keys. WPA3: SAE/Dragonfly "
    "(offline-dictionary-resistant), 192-bit Enterprise mode, OWE for open "
    "networks, forward secrecy; EAP-TLS with client certs is the gold standard.\n\n"
    "## Expert explanation\n\n"
    "Attacks: Evil Twin + captive portals, KRACK-era key reinstalls (patched but "
    "unpatched IoT lingers), PMKID harvesting (no client needed), and downgrade "
    "to WPA2/PSK. Deploy: WPA3-Enterprise + EAP-TLS, unique RADIUS secrets, "
    "rogue-AP detection (WIPS), and certificate lifecycle automation. Hunt: "
    "duplicate SSIDs on odd BSSIDs, deauth floods (a prelude to handshake "
    "capture), and EAP method downgrades.",
    ["Personal = shared password; Enterprise = per-user 802.1X/EAP",
     "WPA3 SAE resists offline cracking; EAP-TLS is the gold standard",
     "Evil Twins, deauth and downgrades are the live threats — WIPS + certs"],
    "intermediate"),
  ],
  "wireshark-packets": [(
    "TCP three-way handshake, visualised",
    "## Simple explanation\n\n"
    "Before TCP sends data, both sides shake hands to agree on numbering. Client "
    "says SYN ('let's talk, starting at 1000'), server replies SYN-ACK ('agreed, "
    "I'll start at 5000'), client confirms ACK. Three packets — connection open.\n\n"
    "## Technical explanation\n\n"
    "Each side picks an Initial Sequence Number (randomised, RFC 9293) and the "
    "peer acknowledges with ISN+1. Options ride the SYN/SYN-ACK: MSS, window "
    "scaling, SACK-permitted, timestamps. Read it in Wireshark: relative sequence "
    "numbers on, filter `tcp.flags.syn==1`.\n\n"
    "```\n"
    "Client                                    Server\n"
    "  |  SYN  seq=1000                         |\n"
    "  |--------------------------------------->|\n"
    "  |        SYN-ACK  seq=5000 ack=1001       |\n"
    "  |<---------------------------------------|\n"
    "  |  ACK  seq=1001 ack=5001                 |\n"
    "  |--------------------------------------->|\n"
    "  |  ESTABLISHED — data flows both ways     |\n"
    "```\n\n"
    "## Expert explanation\n\n"
    "Half-open SYNs with no ACK = scanning (or SYN flood — check backlog vs SYN "
    "cookies). Simultaneous-open (both sides SYN at once) is legal but rare; "
    "SYN-ACKs with no matching SYN indicate spoofed floods or asymmetric "
    "captures. Forensics: ISN predictability enables blind injection — modern "
    "stacks randomise, embedded ones often don't. Baseline handshake latency per "
    "path; spikes precede routing or firewall trouble.",
    ["SYN → SYN-ACK → ACK with randomised sequence numbers",
     "Options negotiate MSS, scaling and SACK on the handshake",
     "Half-open SYNs mean scans or floods; check SYN cookies and backlogs"],
    "intermediate"),
    (
    "Connection teardown and TCP flags",
    "## Simple explanation\n\n"
    "TCP closes politely: each side says FIN ('I'm done') and the other "
    "acknowledges — four messages total. Or rudely: one RST ('go away') kills it "
    "instantly. Firewalls and intrusion systems inject RSTs to murder bad sessions.\n\n"
    "## Technical explanation\n\n"
    "Graceful close: FIN→ACK from each side independently (half-close legal — one "
    "side can keep sending). States walk FIN-WAIT → CLOSE-WAIT → LAST-ACK → "
    "TIME-WAIT (2MSL) → CLOSED. Flags at a glance: SYN opens, ACK confirms, FIN "
    "closes, RST aborts, PSH pushes to the app now, URG marks urgent data "
    "(rare/abused).\n\n"
    "```\n"
    "Side A                                      Side B\n"
    "  |  FIN  seq=9001                          |\n"
    "  |--------------------------------------->|\n"
    "  |           ACK  ack=9002                 |\n"
    "  |<---------------------------------------|\n"
    "  |           FIN  seq=4401                 |\n"
    "  |<---------------------------------------|\n"
    "  |  ACK  ack=4402   (TIME-WAIT → CLOSED)   |\n"
    "  |--------------------------------------->|\n"
    "```\n\n"
    "## Expert explanation\n\n"
    "TIME-WAIT pileups exhaust ephemeral ports on busy NAT/proxies (tune "
    "net.ipv4.ip_local_port_range and reuse). RST without prior traffic = "
    "filtering, IPS kills, or scans answered by closed ports. Evasion: FIN-only "
    "and Xmas scans probe stateless filters; overlapping segments with different "
    "payloads attack reassembly (IDS evasion). Hunt: RST rates per flow and FIN "
    "without data — both signal control-plane games.",
    ["Graceful FIN exchange (4 messages) vs abortive RST",
     "SYN/ACK/FIN/RST/PSH/URG each have one job — know all six",
     "TIME-WAIT exhaustion and RST evasion are the operational edge cases"],
    "intermediate"),
    (
    "Sequence numbers, windowing and retransmission",
    "## Simple explanation\n\n"
    "TCP numbers every byte so nothing gets lost or reordered. The **window** is "
    "how much the receiver can hold at once — 'send me 64KB, then wait'. Lost "
    "packets get resent automatically. It is why downloads survive bad Wi-Fi.\n\n"
    "## Technical explanation\n\n"
    "Sequence numbers count bytes (SYN/FIN each consume one); ACKs are cumulative "
    "(ack=N means 'have everything below N'). Sliding window = min(receiver "
    "window, congestion window); window scaling (RFC 7323) extends beyond 64KB. "
    "Loss recovery: RTO timers, fast retransmit on 3 duplicate ACKs, SACK blocks "
    "naming exact gaps. Congestion control: slow start → avoidance (AIMD/CUBIC).\n\n"
    "## Expert explanation\n\n"
    "Diagnose by pattern: dup-ACK + retransmit = loss; zero window = starved "
    "receiver (slow app, not network); window-full + no ACK = dead peer or "
    "blackhole; spurious retransmits = reordering mistaken for loss. Security: "
    "injected RST/FIN needs in-window sequence numbers (harder with randomised "
    "ISNs); tiny windows can throttle exfiltration detection. Baseline per-path "
    "RTT and loss — deviations are early warning.",
    ["Bytes are numbered; ACKs cumulative; windows pace the sender",
     "Loss recovery via timers, dup-ACKs and SACK; congestion via slow-start/AIMD",
     "Zero windows, dup-ACKs and blackholes each have a signature — read them"],
    "advanced"),
    (
    "UDP communication and ephemeral ports",
    "## Simple explanation\n\n"
    "UDP just sends — no handshake, no tracking. And every connection, TCP or UDP, "
    "needs a return address: clients grab a temporary **ephemeral port** (usually "
    "49152–65535) so replies find their way back. The server's port is famous; the "
    "client's is disposable.\n\n"
    "## Technical explanation\n\n"
    "Ephemeral range per IANA: 49152–65535 (Linux defaults 32768–60999 "
    "historically); sockets bind them automatically on connect(). UDP 'connections' "
    "exist only as firewall/NAT state entries with idle timeouts — no teardown "
    "packet ever arrives. DNS retries, QUIC connection IDs and RTP sequence "
    "numbers are app-layer reliability atop the datagram.\n\n"
    "```\n"
    "10.0.0.5:52418  ---- UDP datagram ---->  8.8.8.8:53\n"
    "10.0.0.5:52418  <--- UDP reply   ------  8.8.8.8:53\n"
    "(no handshake, no teardown — state lives only in middleboxes)\n"
    "```\n\n"
    "## Expert explanation\n\n"
    "Ephemeral exhaustion (TIME-WAIT on TCP, tuple collisions on UDP NAT) breaks "
    "busy proxies — monitor port usage, expand ranges, reuse aggressively. "
    "Forensics: NAT hides clients behind one IP, so log translations with "
    "timestamps or attribution dies. Hunt: ephemeral→ephemeral flows (P2P/tunnel "
    "shapes), UDP 'sessions' outliving sane timeouts (beaconing), and DNS from "
    "non-53 sources (tunneling tell).",
    ["Clients use disposable ephemeral ports; servers use famous ones",
     "UDP state exists only in firewall/NAT tables with timeouts",
     "Exhaustion breaks proxies; log NAT translations or lose attribution"],
    "intermediate"),
  ],
  "firewalls-network-security": [(
    "NAT, PAT and port forwarding",
    "## Simple explanation\n\n"
    "**NAT** lets a whole office share one public IP: the router rewrites private "
    "addresses on the way out and remembers who asked. **Port forwarding** is the "
    "reverse — deliberately punching one inbound hole (say, to a game server).\n\n"
    "## Technical explanation\n\n"
    "Source NAT/PAT (NAPT): many privates → one public by rewriting "
    "source IP:port with a state-table mapping; destination NAT reverses for "
    "inbound services. Static NAT is 1:1. Port triggering opens inbound "
    "dynamically after matching outbound. Carrier-grade NAT stacks a second "
    "layer (attribution pain). Stateful tables expire idle entries.\n\n"
    "## Expert explanation\n\n"
    "NAT is address management, not security — filter explicitly anyway. Risks: "
    "forwarded management ports (RDP/SSH straight to LAN), UPnP auto-forwarding "
    "by malware/IoT, and NAT-slipstream-style browser attacks. Operate: deny "
    "inbound by default, review every forward quarterly, disable UPnP on "
    "untrusted segments, and log translations — without NAT logs, one public IP "
    "is an anonymity service.",
    ["PAT multiplexes privates behind one public via state tables",
     "Forwarding and triggering open deliberate inbound paths",
     "NAT isn't security: filter anyway, kill UPnP, log translations"],
    "intermediate"),
    (
    "Proxies, load balancing and tunnelling",
    "## Simple explanation\n\n"
    "A **forward proxy** sits beside you and fetches the web on your behalf "
    "(filtering as it goes). A **reverse proxy** sits in front of servers, taking "
    "the hits and spreading work (**load balancing**). **Tunnelling** wraps one "
    "connection inside another to cross networks safely.\n\n"
    "## Technical explanation\n\n"
    "Forward: explicit (PAC/proxy.pac, CONNECT for HTTPS) or transparent "
    "intercept. Reverse: TLS termination, WAF, caching, header normalisation, "
    "then LB algorithms (round-robin, least-connections, IP-hash, weighted) with "
    "health checks and session persistence. Tunnels: SSH -L/-R/-D, GRE, IPsec, "
    "WireGuard — encapsulation plus optional encryption.\n\n"
    "## Expert explanation\n\n"
    "Choke points cut both ways: proxies give central logging and TLS inspection "
    "(with consent + pinned-app breakage to manage), but a compromised reverse "
    "proxy owns all backend trust. LB pitfalls: X-Forwarded-For spoofing (trust "
    "only your proxy's header), uneven draining during deploys, and health "
    "checks that lie. Hunt: unexpected CONNECT destinations, -R listeners on "
    "servers (reverse tunnels out), and DNS/ICMP tunnels' metronomic shapes.",
    ["Forward proxies filter outbound; reverse proxies shield and balance inbound",
     "LB spreads load with health checks; tunnels encapsulate across boundaries",
     "Centralise logging at proxies; distrust XFF; watch for rogue tunnels"],
    "advanced"),
    (
    "VLANs, firewalls and packet inspection",
    "## Simple explanation\n\n"
    "**VLANs** split one physical network into virtual ones (staff vs guests vs "
    "cameras) so they can't snoop on each other. **Firewalls** guard the doors "
    "between them. Deep inspection reads inside the traffic, not just the "
    "addresses.\n\n"
    "## Technical explanation\n\n"
    "VLANs (802.1Q tags) segment broadcast domains; trunk ports carry tagged "
    "multi-VLAN traffic; inter-VLAN routing passes the firewall. Firewall "
    "generations: packet filter (stateless ACLs) → stateful inspection "
    "(connection tables) → NGFW (application awareness, IPS, TLS inspection, "
    "identity). DPI reassembles flows for signatures and protocol validation.\n\n"
    "## Expert explanation\n\n"
    "VLAN hopping: double-tagging and switch spoofing (DTP) — harden with "
    "explicit access ports, native-VLAN discipline and DTP off. Firewall craft: "
    "default-deny both directions, rule order matters (shadowed rules are dead "
    "rules), log denies, review quarterly. TLS inspection gaps: pinned apps, "
    "DoH/DoT bypass, QUIC over UDP 443 — decrypt-and-inspect policy must name "
    "what it can't see, or the blind spot becomes the breach path.",
    ["VLANs segment LANs; firewalls enforce between them",
     "Stateful → NGFW → DPI: each layer sees deeper into flows",
     "Harden trunks, order rules deliberately, and name inspection blind spots"],
    "advanced"),
  ],
}
