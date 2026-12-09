"""Port & Protocol Mastery Academy seed: curriculum map + protocol KB.

Original XORSHIELD content. The PROTOCOLS list is the expandable knowledge
database: every entry carries the same 14-field structure (port through
memory trick) plus a risk rating and a default-vs-mandatory port note.
"""
from __future__ import annotations

# level, title, description, topic slugs (spiral: topics recur at depth)
ACADEMY_LEVELS = [
  (1, "Networking Foundations", "Networks, ports, protocols, addresses and models.",
   ["networking-fundamentals", "tcpip-model", "osi-model", "ip-subnetting", "tcp-udp"]),
  (2, "Well-Known Ports", "The must-know ports and everyday services.",
   ["network-ports-protocols", "dns-dhcp-http"]),
  (3, "Application-Layer Protocols", "How web, mail, file and name services converse.",
   ["dns-dhcp-http", "network-ports-protocols", "wireshark-packets"]),
  (4, "Transport & Network Protocols", "TCP, UDP, addressing and packet flow.",
   ["tcp-udp", "ip-subnetting", "tcpip-model"]),
  (5, "Security & Authentication", "Encryption, identity and defensive controls.",
   ["encryption-crypto", "auth-authz", "firewalls-network-security"]),
  (6, "Advanced Networking", "Handshakes, flows, inspection and hard cases.",
   ["wireshark-packets", "firewalls-network-security", "network-ports-protocols"]),
]

NONSTANDARD_NOTE = ("Default port, not mandatory: any service can be moved to a "
                    "non-standard port, so confirm with banners and behaviour, never "
                    "the port number alone.")

# port, service, full_name, transport, category, purpose, how_it_works,
# apps, security, vulns, nmap, wireshark, hardening, scenario,
# memory_trick, risk, port_note
PROTOCOLS = [
  {"port": 22, "service": "SSH", "full_name": "Secure Shell",
   "transport": "TCP", "category": "Remote access",
   "purpose": "Encrypted remote shell, file transfer (SCP/SFTP) and tunnelling.",
   "how_it_works": "TCP handshake, version exchange, then a Diffie-Hellman key "
                   "exchange builds an encrypted channel; the client authenticates "
                   "with password, key or certificate before any shell or file "
                   "session starts.",
   "apps": ["OpenSSH", "PuTTY", "VS Code Remote", "Ansible", "Git over SSH"],
   "security": "Strong when key-based with MFA; a top brute-force target when "
               "password-only and internet-facing.",
   "vulns": "Password spraying, stale keys never rotated, root login allowed, "
            "unpatched servers, agent forwarding to untrusted hosts.",
   "nmap": "nmap -sV -p 22 host — banner reveals server version; --script "
           "ssh-auth-methods lists allowed auth.",
   "wireshark": "Filter tcp.port==22. After the cleartext version banner the "
                "payload is opaque — analyse timing, volume and endpoints, not "
                "content.",
   "hardening": "Keys only, disable root and password auth, fail2ban or rate "
                "limits, non-standard management path (VPN/jump host), patch fast.",
   "scenario": "10,000 failed logins overnight from rotating IPs: credential "
               "spray. Block, enforce keys, review for any success (a single "
               "4624-equivalent success changes everything).",
   "memory_trick": "22 = two swans (S-S) swimming a Secure Shell.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 23, "service": "Telnet", "full_name": "Telecommunication Network",
   "transport": "TCP", "category": "Remote access (legacy)",
   "purpose": "Unencrypted remote terminal access — historic, now a finding.",
   "how_it_works": "Raw TCP session carrying keystrokes and screen output as "
                   "plain text, including the username and password at login.",
   "apps": ["Legacy routers/switches", "Industrial controllers", "Old PBX systems"],
   "security": "No confidentiality or integrity: credentials and sessions are "
               "visible to anyone on the path.",
   "vulns": "Credential theft by sniffing, session hijacking, default vendor "
            "passwords on embedded kit.",
   "nmap": "nmap -sV -p 23 host — an open 23 with a login banner is an instant "
           "audit finding.",
   "wireshark": "Filter tcp.port==23 then Follow TCP Stream to read the whole "
                "session, passwords included.",
   "hardening": "Replace with SSH; if a legacy app truly needs it, wrap in an "
                "SSH/VPN tunnel on an isolated VLAN with jump-host access and "
                "full session logging.",
   "scenario": "Vendor insists on Telnet for a controller: refuse raw exposure, "
               "tunnel it, log everything, and diary the replacement.",
   "memory_trick": "23 = 'two-three, plain to see' — no encryption.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 25, "service": "SMTP", "full_name": "Simple Mail Transfer Protocol",
   "transport": "TCP", "category": "Email",
   "purpose": "Relay mail between servers (port 587 submits, 25 relays).",
   "how_it_works": "Client greets (EHLO), declares sender/recipient (MAIL "
                   "FROM, RCPT TO), sends headers+body (DATA), quits. Session "
                   "may upgrade to TLS via STARTTLS.",
   "apps": ["Postfix", "Exchange", "Sendmail", "Mail gateways"],
   "security": "Spam, phishing and spoofing vector; open relays turn your "
               "server into a spam cannon. SPF/DKIM/DMARC authenticate senders.",
   "vulns": "Open relay, missing SPF/DKIM/DMARC, STARTTLS stripping, verbose "
            "banners aiding recon, user enumeration via VRFY.",
   "nmap": "nmap -sV -p 25 host; --script smtp-open-relay tests relaying safely "
           "against your own server.",
   "wireshark": "Filter tcp.port==25. Read envelope vs header From (spoofing "
                "gap) and check for STARTTLS downgrade.",
   "hardening": "Submission on 587 with auth, relay only for owned domains, "
                "publish SPF/DKIM/DMARC, require TLS, disable VRFY/EXPN.",
   "scenario": "Users get CEO-fraud mail 'from' your domain: check DMARC "
               "reports, move policy toward reject, alert the SOC.",
   "memory_trick": "25 = Christmas Day — the season of delivered letters.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 53, "service": "DNS", "full_name": "Domain Name System",
   "transport": "TCP+UDP", "category": "Naming",
   "purpose": "Resolve names to addresses (and much more via record types).",
   "how_it_works": "Stub resolver asks a recursive resolver, which walks root "
                   "to TLD to authoritative servers and caches the answer. UDP "
                   "for small queries, TCP for large answers and zone transfers.",
   "apps": ["BIND", "Unbound", "Windows DNS", "Cloudflare 1.1.1.1", "Pi-hole"],
   "security": "Cache poisoning, hijacking and tunneling (data smuggled inside "
              "queries). DNS logs are a top detection source.",
   "vulns": "Zone transfers to anyone (AXFR), recursion open to the internet "
            "(amplification), DNSSEC unsigned zones, tunneling exfiltration.",
   "nmap": "nmap -sU -sV -p 53 host; --script dns-zone-transfer attempts AXFR.",
   "wireshark": "Filter dns. Watch query names, response codes and TTLs; long "
                "random subdomains suggest tunneling or DGA malware.",
   "hardening": "Restrict recursion and transfers, sign zones (DNSSEC), log and "
               "monitor queries, consider DoT/DoH policy for clients.",
   "scenario": "One host queries 500 random-looking subdomains: isolate, find "
               "the process, capture traffic — likely tunneling or C2.",
   "memory_trick": "53 = 'five-three, where's the address for me?'",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 69, "service": "TFTP", "full_name": "Trivial File Transfer Protocol",
   "transport": "UDP", "category": "File transfer (legacy)",
   "purpose": "Minimal unauthenticated file transfer, mostly for booting kit.",
   "how_it_works": "Lock-step UDP exchange: read/write request, then numbered "
                   "data blocks each acknowledged before the next is sent.",
   "apps": ["PXE boot", "Router/switch config backup", "VoIP phone provisioning"],
   "security": "Zero authentication and zero encryption — anyone can read or "
              "write whatever the server exposes.",
   "vulns": "Config theft, malicious firmware drops, attackers staging "
            "payloads, world-writable directories.",
   "nmap": "nmap -sU -p 69 host — UDP open/filtered plus a trivial read test "
           "confirms exposure.",
   "wireshark": "Filter udp.port==69. Filenames and file bytes are fully "
                "visible in the capture.",
   "hardening": "Bind to the provisioning VLAN only, read-only where possible, "
                "prefer HTTPS boot or SFTP, remove when unused.",
   "scenario": "TFTP open on a user VLAN: assume configs already taken; rotate "
               "device credentials and segment the service.",
   "memory_trick": "69 = 'sixty-nine, no lock, no key' — trivially open.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 80, "service": "HTTP", "full_name": "Hypertext Transfer Protocol",
   "transport": "TCP", "category": "Web",
   "purpose": "Unencrypted web requests and responses.",
   "how_it_works": "Client opens TCP, sends a request line plus headers "
                   "(GET/POST...), server replies with a status code, headers "
                   "and body. Stateless: state rides cookies or tokens.",
   "apps": ["Web servers", "APIs", "Redirect-to-HTTPS listeners", "Captive portals"],
   "security": "Everything readable and modifiable in transit: credentials, "
              "cookies, page content. Downgrade and injection risk.",
   "vulns": "Credential/session theft, mixed-content holes, missing HSTS "
            "allowing SSL-stripping, verbose error pages.",
   "nmap": "nmap -sV -p 80 host --script http-methods,http-headers checks "
           "methods and security headers.",
   "wireshark": "Filter http. Read methods, URLs, status codes and cookies; "
                "404 bursts mean probing, 500s after input mean test harder.",
   "hardening": "Redirect everything to 443, send HSTS, strip server banners, "
                "keep only needed methods and headers.",
   "scenario": "Login form posts over HTTP on hotel Wi-Fi: demonstrate capture "
               "in the lab, then mandate HTTPS + HSTS.",
   "memory_trick": "80 = 'eight-zero, the web hero' — the original web port.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 123, "service": "NTP", "full_name": "Network Time Protocol",
   "transport": "UDP", "category": "Time",
   "purpose": "Synchronise clocks across the estate.",
   "how_it_works": "Client exchanges timestamps with stratum servers, "
                   "computing offset and delay over several rounds, then slews "
                   "the local clock into agreement.",
   "apps": ["chrony", "Windows Time", "Domain controllers", "Network kit"],
   "security": "Skewed clocks break log correlation, Kerberos tickets, "
              "certificates and TOTP. Open NTP also amplifies DDoS.",
   "vulns": "Amplification abuse (monlist), unauthenticated time shifting, "
            "rogue time sources breaking auth.",
   "nmap": "nmap -sU -p 123 host --script ntp-info,ntp-monlist checks "
           "exposure and amplification risk.",
   "wireshark": "Filter ntp. Compare transmit timestamps against capture time; "
                "large jumps flag tampering or misconfiguration.",
   "hardening": "Serve internal clients from your own stratum, restrict "
               "queries, disable monlist, authenticate upstream (NTS).",
   "scenario": "Kerberos logons fail estate-wide after a reboot: check the DC "
               "clock first — five minutes of skew breaks everything.",
   "memory_trick": "123 = counting 'one-two-three' keeps time with me.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 143, "service": "IMAP", "full_name": "Internet Message Access Protocol",
   "transport": "TCP", "category": "Email",
   "purpose": "Read and manage mail kept on the server (use 993 for TLS).",
   "how_it_works": "Client logs in, selects folders, fetches message headers "
                   "or bodies by UID; flags (seen/answered) sync across devices.",
   "apps": ["Dovecot", "Exchange", "Gmail", "Outlook", "Thunderbird"],
   "security": "Plain 143 leaks credentials and mail; even with TLS, password "
              "spraying against IMAP is a common entry point.",
   "vulns": "Credential stuffing, missing TLS, legacy basic auth blocking MFA, "
            "over-permissive app passwords.",
   "nmap": "nmap -sV -p 143,993 host — 143 offering LOGIN in cleartext is a "
           "finding; verify 993 enforces TLS.",
   "wireshark": "Filter tcp.port==143. On plain IMAP, LOGIN lines expose "
                "usernames and passwords directly.",
   "hardening": "Prefer 993 (IMAPS), disable cleartext LOGIN, enforce MFA via "
               "modern auth, throttle and alert on spray patterns.",
   "scenario": "Burst of IMAP failures across 200 mailboxes from one ASN: "
               "password spray — block, force resets on any success, push MFA.",
   "memory_trick": "143 = 'I love you' (1-4-3 letters) — love letters live on servers.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 443, "service": "HTTPS", "full_name": "HTTP over TLS",
   "transport": "TCP", "category": "Web",
   "purpose": "Encrypted, authenticated web traffic — the default web port.",
   "how_it_works": "TCP handshake, then a TLS handshake negotiates ciphers, "
                   "authenticates the server certificate and agrees session "
                   "keys; HTTP then flows inside the encrypted channel.",
   "apps": ["Every modern website and API", "DoH (DNS over HTTPS)", "VPNs over TLS"],
   "security": "Protects content in transit but hides attacker traffic too; "
              "SNI leaks the hostname unless ECH is used.",
   "vulns": "Expired/mismatched certs, weak ciphers, TLS interception gaps, "
            "C2 hiding in HTTPS, phishing on valid HTTPS sites.",
   "nmap": "nmap -sV -p 443 host --script ssl-cert,ssl-enum-ciphers reviews "
           "certificates and cipher strength.",
   "wireshark": "Filter tls. Inspect ClientHello (SNI, versions, ciphers) and "
                "certificates; JA3 fingerprints identify clients.",
   "hardening": "TLS 1.2+ with strong ciphers, HSTS, valid monitored certs, "
               "decrypt-and-inspect at the edge where policy allows.",
   "scenario": "Beaconing to an unknown IP on 443 with no DNS and odd JA3: "
               "treat as C2 until proven otherwise — isolate and hunt.",
   "memory_trick": "443 = 'four-four-three, lock the web for me' (padlock port).",
   "risk": "low", "port_note": NONSTANDARD_NOTE},
  {"port": 445, "service": "SMB", "full_name": "Server Message Block",
   "transport": "TCP", "category": "File sharing",
   "purpose": "Windows file, printer and named-pipe sharing (direct over TCP).",
   "how_it_works": "Client negotiates dialect, authenticates (NTLM/Kerberos), "
                   "then opens tree shares and files; signing can bind each "
                   "message to the session.",
   "apps": ["Windows shares", "Samba", "NAS devices", "Group Policy delivery"],
   "security": "Lateral-movement highway: EternalBlue-era worms, NTLM relay "
              "and share scraping all ride 445. Never internet-facing.",
   "vulns": "SMBv1, unsigned SMB (relay), null/anonymous sessions, world-open "
            "shares, unpatched dialect flaws.",
   "nmap": "nmap -sV -p 445 host --script smb-protocols,smb-security-mode "
           "reports dialects and signing state.",
   "wireshark": "Filter tcp.port==445. Check dialect, signing flags and "
                "accessed share/file names for lateral movement.",
   "hardening": "Disable SMBv1, require signing, least-privilege shares, block "
               "445 at every boundary, patch relentlessly.",
   "scenario": "445 connections fanning workstation-to-workstation at 3am: "
               "worm or ransomware spread — isolate the swarm immediately.",
   "memory_trick": "445 = 'four-four-five keeps files alive' — and worms too.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 3306, "service": "MySQL", "full_name": "MySQL Database Protocol",
   "transport": "TCP", "category": "Databases",
   "purpose": "Client/server access to MySQL and MariaDB databases.",
   "how_it_works": "Client connects, server sends a greeting with auth-plugin "
                   "details, client answers the challenge, then SQL and result "
                   "sets flow (optionally over TLS).",
   "apps": ["MySQL", "MariaDB", "WordPress stacks", "LAMP applications"],
   "security": "Databases hold the crown jewels; an exposed 3306 invites "
              "brute force, weak-credential entry and direct data theft.",
   "vulns": "Internet exposure, root/weak credentials, unencrypted links, "
            "over-broad GRANTs, unpatched RCEs.",
   "nmap": "nmap -sV -p 3306 host — the greeting banner discloses version; "
           "--script mysql-* enumerates further on your own hosts.",
   "wireshark": "Filter tcp.port==3306. Without TLS, queries and result rows "
                "are readable in the capture.",
   "hardening": "Private subnets only, strong unique accounts, least-privilege "
               "grants, TLS required, audit logins.",
   "scenario": "3306 open to the world with root:root: assume breach — take it "
               "offline, rotate every credential, review binlogs for theft.",
   "memory_trick": "3306 = 'three-three-oh-six, the data store for quick picks'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 3389, "service": "RDP", "full_name": "Remote Desktop Protocol",
   "transport": "TCP", "category": "Remote access",
   "purpose": "Full graphical Windows remote sessions.",
   "how_it_works": "Negotiation (often with NLA pre-authentication), TLS "
                   "channel setup, credential exchange, then encrypted "
                   "screen/keyboard/mouse streams, optionally via UDP transport.",
   "apps": ["Windows Remote Desktop", "RD Gateway", "Azure Virtual Desktop"],
   "security": "Top ransomware vector when exposed: brute force, BlueKeep-era "
              "flaws and session theft. Gate it behind VPN/Gateway + MFA.",
   "vulns": "Internet exposure, NLA disabled, weak passwords, unpatched RCE, "
            "unlimited login attempts.",
   "nmap": "nmap -sV -p 3389 host --script rdp-enum-encryption reports the "
           "security layer and protocols offered.",
   "wireshark": "Filter tcp.port==3389. Verify TLS negotiation and NLA; "
                "failed-then-success bursts indicate brute force.",
   "hardening": "VPN or RD Gateway only, NLA + MFA enforced, lockout policy, "
               "patch within days, alert on external attempts.",
   "scenario": "Thousands of 3389 logins from abroad with one success: contain "
               "that host now — assume an operator, not a scanner.",
   "memory_trick": "3389 = 'three-three-eight-nine, Windows desktops online'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 20, "service": "FTP Data", "full_name": "File Transfer Protocol (Data)",
   "transport": "TCP", "category": "File transfer",
   "purpose": "Carries file contents and directory listings for classic FTP.",
   "how_it_works": "Negotiated over the control channel (21): in active mode "
                   "the server connects BACK to the client from port 20; in "
                   "passive mode the client opens a data connection to a server "
                   "high port instead.",
   "apps": ["Legacy file servers", "Embedded device updates", "Mainframe transfers"],
   "security": "Cleartext file contents; active mode needs inbound firewall "
              "holes to clients, which modern networks refuse.",
   "vulns": "Sniffed file contents, FTP bounce attacks via PORT commands, "
            "firewall/NAT breakage forcing risky rules.",
   "nmap": "Rarely scanned directly — enumerate 21 first, then read the PASV "
           "response to find the real data ports.",
   "wireshark": "Filter tcp.port==20 for active-mode transfers; follow the "
              "control stream on 21 to see filenames before content moves.",
   "hardening": "Prefer SFTP; if FTP must stay, use passive mode behind a "
               "stateful firewall with an FTP helper, on an isolated segment.",
   "scenario": "Firewall logs show inbound connections to random client high "
               "ports from a server's port 20: active FTP piercing your rules — "
               "move the feed to SFTP.",
   "memory_trick": "20 = data before 21 = talk: twenty ferries, twenty-one orders.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 21, "service": "FTP Control", "full_name": "File Transfer Protocol (Control)",
   "transport": "TCP", "category": "File transfer",
   "purpose": "Commands, credentials and transfer negotiation for FTP sessions.",
   "how_it_works": "Client logs in with USER/PASS in cleartext, then issues "
                   "RETR/STOR/LIST while the server opens the separate data "
                   "channel agreed via PORT or PASV.",
   "apps": ["Legacy file servers", "Web-host uploads", "IoT firmware drops"],
   "security": "Credentials, commands and filenames all cleartext; anonymous "
              "FTP still exposes data on forgotten servers.",
   "vulns": "Credential sniffing, anonymous access with writable dirs, bounce "
            "attacks, unpatched daemon RCEs.",
   "nmap": "nmap -sV -p 21 host; --script ftp-anon tests anonymous login on "
           "your own systems.",
   "wireshark": "Filter tcp.port==21 and read the whole session: logins, "
              "filenames and PORT/PASV negotiations in plain view.",
   "hardening": "Replace with SFTP; otherwise disable anonymous, chroot users, "
               "allowlist IPs, and log every transfer.",
   "scenario": "An 'ftp-backup' login from an unknown IP at 2am pulling the "
               "customer folder: kill the session, rotate creds, check what left.",
   "memory_trick": "21 = 'two-one gets files done' — the foreman port.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 67, "service": "DHCP Server", "full_name": "Dynamic Host Configuration Protocol (Server)",
   "transport": "UDP", "category": "Network services",
   "purpose": "Hands out IP addresses, gateways, DNS and boot options to clients.",
   "how_it_works": "Client broadcasts DISCOVER; servers OFFER; client REQUESTs "
                   "one; the winner ACKs (DORA). Servers listen on UDP 67, "
                   "clients on UDP 68.",
   "apps": ["Routers", "Windows DHCP", "ISC Kea", "Cloud VPC DHCP"],
   "security": "No authentication by default: rogue servers can hijack "
              "gateways/DNS for whole subnets (DHCP spoofing).",
   "vulns": "Rogue DHCP servers, starvation (address-pool exhaustion), "
            "malicious option 121 routes or WPAD URLs.",
   "nmap": "nmap -sU -p 67 --script dhcp-discover host broadcasts a DISCOVER "
           "and prints every server that answers.",
   "wireshark": "Filter bootp. Watch for two servers answering one client, or "
              "options pointing DNS at an unknown IP.",
   "hardening": "DHCP snooping on switches (trust only uplink ports), pool "
               "monitoring, static reservations for critical hosts.",
   "scenario": "Half the office resolves banking sites to one odd IP: a rogue "
               "DHCP server dealt a malicious DNS address — find its switchport.",
   "memory_trick": "67 = server's heaven (six-seven): servers serve from 67.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 68, "service": "DHCP Client", "full_name": "Dynamic Host Configuration Protocol (Client)",
   "transport": "UDP", "category": "Network services",
   "purpose": "Receives the server's OFFER/ACK during address assignment.",
   "how_it_works": "After broadcasting from UDP 68, the client listens on the "
                   "same port for unicast or broadcast replies completing DORA, "
                   "then configures its stack and renews at half-lease (T1).",
   "apps": ["Every DHCP client stack", "Laptops", "Phones", "Printers"],
   "security": "Client-side risk is accepting poisoned answers: wrong gateway "
              "or DNS silently reroutes all traffic.",
   "vulns": "Accepting rogue-server leases, stale leases after VLAN moves, "
            "fingerprinting of device types via option requests.",
   "nmap": "Not scanned directly — observe with dhcp-discover from the "
           "server side and client logs on the host.",
   "wireshark": "Filter udp.port==68 to see what the client was told; compare "
              "each lease against the authorised server's scope.",
   "hardening": "Same as 67 plus host validation: 802.1X/NAC so rogue devices "
               "and servers never join the segment.",
   "scenario": "A laptop keeps losing its gateway after roaming: stale lease "
               "from the old VLAN — release/renew and check scope design.",
   "memory_trick": "68 = client ate (six-eight): clients eat leases on 68.",
   "risk": "low", "port_note": NONSTANDARD_NOTE},
  {"port": 88, "service": "Kerberos", "full_name": "Kerberos Authentication Protocol",
   "transport": "TCP+UDP", "category": "Authentication",
   "purpose": "Ticket-based single sign-on for Windows domains (Active Directory).",
   "how_it_works": "Client gets a ticket-granting ticket from the KDC (AS "
                   "exchange), then swaps service tickets per resource (TGS "
                   "exchange) — passwords never cross the wire again; UDP for "
                   "small tickets, TCP for large ones.",
   "apps": ["Active Directory", "Windows logon", "SSO to file/print/web apps"],
   "security": "Domain keys to the kingdom: Golden/Silver Ticket forgery, "
              "Kerberoasting (crackable service tickets), AS-REP roasting.",
   "vulns": "Weak service-account passwords, unconstrained delegation, "
            "unsynchronised clocks breaking validation, NTLM fallback abuse.",
   "nmap": "nmap -sV -p 88 host confirms the KDC; Kerbrute enumerates users "
           "via pre-auth responses on your own domain.",
   "wireshark": "Filter kerberos. Watch AS-REQ/REP and TGS exchanges; RC4 "
              "encryption types and odd SPNs merit review.",
   "hardening": "Strong managed service passwords (gMSA), AES only, "
               "constrained delegation, tiered admin model, short ticket life.",
   "scenario": "One account requests service tickets for every SQL SPN in an "
               "hour: Kerberoasting in progress — force rotation, hunt the host.",
   "memory_trick": "88 = two snowmen guarding the gate — Kerberos, the three-headed guard dog, doubled.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 110, "service": "POP3", "full_name": "Post Office Protocol v3",
   "transport": "TCP", "category": "Email",
   "purpose": "Downloads mailbox mail to a single device (usually deleting it).",
   "how_it_works": "Client authenticates with USER/PASS, LISTS messages, "
                   "RETRieves each, optionally DELEtes; state lives on the "
                   "device, not the server.",
   "apps": ["Legacy mail clients", "Outlook POP mode", "Embedded fetchers"],
   "security": "Cleartext credentials and mail by default; downloads scatter "
              "sensitive mail across unmanaged devices.",
   "vulns": "Sniffed logins, APOP downgrade, mail hoarded on lost laptops, "
            "servers left on 110 beside 995.",
   "nmap": "nmap -sV -p 110 host; --script pop3-capabilities shows AUTH "
           "methods and STLS support.",
   "wireshark": "Filter tcp.port==110. Read USER/PASS and message bodies "
              "directly unless STLS upgraded the session.",
   "hardening": "Move users to IMAPS with MFA; if POP3 stays, require STLS, "
               "strong passwords, and device encryption.",
   "scenario": "Finance mail found on a stolen home laptop fetched via POP3: "
               "assume the mailbox is public — reset, review rules, enable MFA.",
   "memory_trick": "110 = 'one-one-oh, mail down below' — POP pulls mail DOWN.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 135, "service": "MS-RPC Mapper", "full_name": "Microsoft RPC Endpoint Mapper",
   "transport": "TCP", "category": "Windows services",
   "purpose": "Tells clients which high port each RPC service lives on.",
   "how_it_works": "Client queries the mapper (epmapper) for an interface "
                   "UUID; the mapper replies with the dynamic port, and the "
                   "client connects there for the real RPC call.",
   "apps": ["Windows DCOM/WMI", "Exchange", "Remote management tooling"],
   "security": "Recon goldmine (lists services) and historic RCE target "
              "(Blaster-era flaws); never internet-facing.",
   "vulns": "Unauthenticated endpoint enumeration, legacy RPC RCEs, coerced "
            "authentication (PetitPotam-style) via reachable pipes.",
   "nmap": "nmap -p 135 --script msrpc-enum host lists registered endpoints "
           "and their ports.",
   "wireshark": "Filter tcp.port==135. Endpoint queries name interface UUIDs — "
              "map them to services to profile the host.",
   "hardening": "Block 135 at every boundary, restrict RPC to admin hosts, "
               "patch monthly, disable unused RPC services.",
   "scenario": "External scan hits 135 on a 'web server': misplaced Windows "
               "host or NAT mistake — pull it inside now.",
   "memory_trick": "135 = 'one-three-five keeps DCOM alive' — the receptionist port.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 137, "service": "NetBIOS-NS", "full_name": "NetBIOS Name Service",
   "transport": "UDP", "category": "Windows services",
   "purpose": "Resolves NetBIOS computer names to IPs on local networks.",
   "how_it_works": "Broadcast (or WINS-server) name queries and registrations "
                   "over UDP; responses carry the claimant's IP and name flags.",
   "apps": ["Legacy Windows browsing", "Samba", "Old printers"],
   "security": "Spoofable by design: name-query poisoning (Responder-style) "
              "captures NTLM hashes on the LAN.",
   "vulns": "NBNS spoofing, name-conflict denial, information leakage of "
            "hostnames, users and domains.",
   "nmap": "nmap -sU -p 137 --script nbstat host dumps the remote name table "
           "(hosts, users, domain).",
   "wireshark": "Filter nbns. Multiple answers to one query, or answers from "
              "unexpected MACs, mean poisoning.",
   "hardening": "Disable NetBIOS where DNS suffices, block 137/138/139 "
               "between VLANs, deploy SMB signing to blunt relay.",
   "scenario": "Helpdesk creds replayed minutes after a victim opened a share "
               "link: NBNS spoofing harvested the hash — hunt the poisoner.",
   "memory_trick": "137 = names: 'one-three-seven, what's your name, heaven?'",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 138, "service": "NetBIOS-DGM", "full_name": "NetBIOS Datagram Service",
   "transport": "UDP", "category": "Windows services",
   "purpose": "Connectionless NetBIOS messaging: browser elections, notifications.",
   "how_it_works": "Unreliable UDP datagrams to names or groups — used by the "
                   "Computer Browser service and legacy logon notifications.",
   "apps": ["Legacy Windows browsing", "Samba browsing", "Old domain logons"],
   "security": "Unauthenticated broadcasts: spoofed elections and announcements "
              "aid LAN man-in-the-middle setups.",
   "vulns": "Browser-election rigging, spoofed datagrams, amplification in "
            "reflection attacks.",
   "nmap": "nmap -sU -p 137,138 host — 138 open alongside 137 confirms the "
           "legacy NetBIOS stack is live.",
   "wireshark": "Filter nbdgm. Unexpected master-browser claims or logon "
              "scripts announced from odd hosts are suspect.",
   "hardening": "Same as 137: disable the stack, segment it away, prefer DNS "
               "and AD-native discovery everywhere.",
   "scenario": "A workstation declares itself master browser every minute: "
               "annoyance or attacker staging browse-list control — investigate.",
   "memory_trick": "138 = datagramslate: 'one-three-eight, broadcast the debate'.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 139, "service": "NetBIOS-SSN", "full_name": "NetBIOS Session Service",
   "transport": "TCP", "category": "Windows services",
   "purpose": "Session-based file/print sharing over NetBIOS (SMB-over-NetBIOS).",
   "how_it_works": "TCP session setup with NetBIOS session request (calling "
                   "and called names), then SMB commands ride inside — the "
                   "pre-445 way to reach shares.",
   "apps": ["Legacy Windows shares", "Samba (NBT mode)", "Old NAS boxes"],
   "security": "Same share risks as 445 plus legacy protocol quirks; still "
              "abused for NTLM capture and relay.",
   "vulns": "Null sessions, share enumeration, NTLMv1 downgrade, relay to "
            "unsigned targets.",
   "nmap": "nmap -p 139 --script smb-enum-shares,smb-security-mode host "
           "audits shares and signing over NBT.",
   "wireshark": "Filter tcp.port==139. Session setups name the target share; "
              "failed-then-null sessions suggest enumeration.",
   "hardening": "Disable NBT; serve SMB over 445 only with signing required; "
               "block 139 everywhere it isn't explicitly needed.",
   "scenario": "Share enumeration spray across the subnet over 139: recon for "
               "a relay or ransomware run — trace the source host.",
   "memory_trick": "139 = sessions: 'one-three-nine keeps the share pipeline'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 161, "service": "SNMP", "full_name": "Simple Network Management Protocol",
   "transport": "UDP", "category": "Management",
   "purpose": "Polls device health, counters and configuration (routers, switches, printers).",
   "how_it_works": "Manager sends GET/WALK requests naming OIDs; the agent "
                   "replies with values. v1/v2c authenticate with a community "
                   "string (a password in cleartext); v3 adds users, auth and "
                   "privacy (encryption).",
   "apps": ["PRTG", "Zabbix", "LibreNMS", "Router/switch agents"],
   "security": "v1/v2c strings cross in cleartext and default to 'public' / "
              "'private' — full device readout and often write access.",
   "vulns": "Default community strings, SNMP write access, info disclosure "
            "(ARP tables, routes, users), reflection amplification.",
   "nmap": "nmap -sU -p 161 --script snmp-info,snmp-brute host audits strings "
           "and data on your own kit.",
   "wireshark": "Filter udp.port==161. Community strings and OIDs are visible "
              "for v1/v2c; v3 shows encrypted scoped PDUs.",
   "hardening": "SNMPv3 with authPriv only, unique credentials per device, "
               "restrict managers by ACL, disable write communities.",
   "scenario": "Attacker walks your core switch with 'public' and maps the "
               "whole topology: rotate to v3 everywhere and audit what leaked.",
   "memory_trick": "161 = 'one-six-one, ask what the switches have done'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 162, "service": "SNMP Traps", "full_name": "SNMP Trap Receiver",
   "transport": "UDP", "category": "Management",
   "purpose": "Receives unsolicited alerts (traps/informs) pushed by agents.",
   "how_it_works": "Agents fire trap datagrams at the manager's UDP 162 on "
                   "events (link down, reboot, threshold crossed); INFORMs add "
                   "acknowledgement, traps are fire-and-forget.",
   "apps": ["NMS trap receivers", "Zabbix", "Nagios", "SolarWinds"],
   "security": "Spoofed traps can flood NMS consoles or hide real outages; "
              "trap contents may leak topology details.",
   "vulns": "Unauthenticated trap floods, spoofed 'all clear' traps, v1/v2c "
            "strings visible in transit.",
   "nmap": "Rarely probed (receiver-only) — verify with snmptrap test sends "
           "from your own agents instead.",
   "wireshark": "Filter udp.port==162. Correlate trap senders against the "
              "managed inventory; unknown senders are suspect.",
   "hardening": "Accept traps only from managed IPs, prefer SNMPv3 INFORMs, "
               "alert on trap storms as well as silence.",
   "scenario": "Link-down traps arrive for circuits that are actually up: "
               "spoofed traps masking a real outage elsewhere — verify out "
               "of band.",
   "memory_trick": "162 = traps: 'one-six-two, the device calls you'.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 179, "service": "BGP", "full_name": "Border Gateway Protocol",
   "transport": "TCP", "category": "Routing",
   "purpose": "Exchanges reachability between autonomous systems — the internet's routing glue.",
   "how_it_works": "Peers open TCP 179, exchange OPEN/UPDATE messages listing "
                   "prefixes and AS paths, then keepalives hold the session; "
                   "best-path selection prefers policy, then shortest AS path.",
   "apps": ["ISP routers", "Cloud interconnects", "Enterprise multi-homing"],
   "security": "Hijacks and leaks reroute nations' traffic (no built-in "
              "authentication of prefix ownership without RPKI).",
   "vulns": "Prefix hijacking, route leaks, session reset attacks, missing MD5/TCP-AO "
            "session auth, unfiltered customer announcements.",
   "nmap": "BGP peers shouldn't answer strangers — test reachability from an "
           "authorised peer, never the open internet.",
   "wireshark": "Filter tcp.port==179. Review UPDATEs for unexpected "
              "origin ASes or de-aggregated (leaked) prefixes.",
   "hardening": "Prefix filters + max-prefix limits, RPKI origin validation, "
               "TCP MD5/AO on sessions, GTSM (TTL security).",
   "scenario": "Your /24 suddenly originates from a foreign AS: hijack — "
               "alert upstreams, publish ROAs, announce more-specifics.",
   "memory_trick": "179 = 'one-seven-nine keeps the whole net online'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 389, "service": "LDAP", "full_name": "Lightweight Directory Access Protocol",
   "transport": "TCP", "category": "Directory",
   "purpose": "Reads (and writes) directory data: users, groups, devices.",
   "how_it_works": "Client BINDs (anonymous, simple password, or SASL), then "
                   "SEARCHes the DIT with filters like (sAMAccountName=jdoe); "
                   "results return as entries with attributes.",
   "apps": ["Active Directory", "OpenLDAP", "JumpCloud", "App SSO lookups"],
   "security": "Simple binds send credentials in cleartext; anonymous binds "
              "can enumerate the whole directory for attackers.",
   "vulns": "Cleartext binds, anonymous enumeration, LDAP injection in apps, "
            "over-permissive ACLs exposing secrets in attributes.",
   "nmap": "nmap -sV -p 389 host; --script ldap-search,ldap-rootdse probes "
           "naming contexts on your own servers.",
   "wireshark": "Filter tcp.port==389. Read bind DNs, filters and returned "
              "attributes — attacker enumeration stands out by volume.",
   "hardening": "LDAPS (636) or StartTLS required, disable anon bind, strip "
               "secrets from readable attributes, audit search patterns.",
   "scenario": "One service account dumps 40k user objects overnight: "
               "compromised reader or rogue sync — disable and scope the ACL.",
   "memory_trick": "389 = 'three-eight-nine keeps the directory online'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 465, "service": "SMTPS", "full_name": "SMTP over Implicit TLS",
   "transport": "TCP", "category": "Email",
   "purpose": "Message submission wrapped in TLS from the first byte.",
   "how_it_works": "TLS handshake immediately on connect (no STARTTLS "
                   "upgrade), then the normal SMTP dialogue inside the "
                   "encrypted channel; authenticated submission for mail apps.",
   "apps": ["Gmail/Outlook submission", "Mail apps", "Printers and scanners"],
   "security": "Immune to STARTTLS stripping by design; still needs strong "
              "auth or attackers relay spam through your accounts.",
   "vulns": "Weak credentials on submission, outdated TLS accepted, "
            "certificates never validated by embedded senders.",
   "nmap": "nmap -sV -p 465 --script ssl-cert,ssl-enum-ciphers host grades "
           "the TLS the port mandates.",
   "wireshark": "Filter tcp.port==465. You should see only a TLS handshake "
              "then ciphertext — any cleartext SMTP here is a finding.",
   "hardening": "TLS 1.2+ only, valid certificates, MFA/app-passwords, rate "
               "limits and anomaly alerts per sender.",
   "scenario": "A scanner's stored credential starts submitting 5k msgs/hour: "
               "compromised device account — revoke and scope senders.",
   "memory_trick": "465 = 'four-six-five keeps mail alive' — TLS from hello.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 514, "service": "Syslog", "full_name": "System Logging Protocol",
   "transport": "TCP+UDP", "category": "Logging",
   "purpose": "Centralised log collection from network gear, servers and apps.",
   "how_it_works": "Senders push facility/severity-tagged messages (UDP "
                   "classic, TCP or TLS for reliability) to collectors that "
                   "parse, store and forward to SIEM.",
   "apps": ["rsyslog", "syslog-ng", "Graylog", "SIEM ingestion"],
   "security": "UDP syslog is spoofable and lossy; logs in cleartext leak "
              "credentials and PII; blind collectors mean blind SOC.",
   "vulns": "Spoofed log injection, log floods hiding attacks, cleartext "
            "secrets in messages, unauthenticated relays.",
   "nmap": "nmap -sU -sV -p 514 host — open collectors answer nothing, so "
           "verify by sending a test event instead.",
   "wireshark": "Filter udp.port==514 or tcp.port==514. Unknown senders or "
              "gaps during incidents indicate tampering.",
   "hardening": "TLS syslog (6514) from allowlisted senders, clock sync, "
               "tamper-evident storage, alert on source silence.",
   "scenario": "Firewall logs stop 10 minutes before the breach window: "
               "suppressed or flooded — treat the gap as attacker action.",
   "memory_trick": "514 = 'five-one-four, logs at the door'.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 587, "service": "SMTP Submission", "full_name": "SMTP Message Submission",
   "transport": "TCP", "category": "Email",
   "purpose": "Authenticated mail submission from users and apps (the modern default).",
   "how_it_works": "Client connects, STARTTLS upgrades to encryption, "
                   "AUTHenticates (password, OAuth bearer), then submits; "
                   "relaying to arbitrary senders is refused without auth.",
   "apps": ["Mail clients", "Web apps", "SaaS notification senders"],
   "security": "Account-takeover-to-spam pipeline: phished credentials "
              "immediately become spam cannons without MFA and limits.",
   "vulns": "Password-only auth, missing rate limits, STARTTLS stripping on "
            "opportunistic setups, legacy AUTH mechanisms.",
   "nmap": "nmap -sV -p 587 --script smtp-commands,smtp-enum-users host "
           "lists AUTH and extensions on your server.",
   "wireshark": "Filter tcp.port==587. Confirm STARTTLS upgrades before AUTH; "
              "AUTH PLAIN in cleartext is a critical finding.",
   "hardening": "Require STARTTLS + strong auth (OAuth2/MFA), per-user rate "
               "limits, geo-velocity alerts, DMARC on the domain.",
   "scenario": "A user's 587 logins from two continents within minutes, then "
               "bulk sends: takeover — lock, revoke tokens, purge the queue.",
   "memory_trick": "587 = 'five-eight-seven sends your mail to heaven'.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 636, "service": "LDAPS", "full_name": "LDAP over TLS/SSL",
   "transport": "TCP", "category": "Directory",
   "purpose": "Encrypted directory access — LDAP wrapped in TLS.",
   "how_it_works": "TLS handshake first (implicit, like HTTPS), then the "
                   "standard BIND/SEARCH dialogue inside; certificates "
                   "authenticate the server.",
   "apps": ["Active Directory LDAPS", "Secure app directory lookups", "VPN auth backends"],
   "security": "Protects binds and directory data in transit; clients that "
              "skip certificate validation silently lose everything.",
   "vulns": "Unvalidated certs (MITM), weak TLS versions, anonymous bind "
            "still enabled, over-broad read ACLs.",
   "nmap": "nmap -sV -p 636 --script ssl-cert host — check issuer, expiry "
           "and hostname match for every DC.",
   "wireshark": "Filter tcp.port==636. Expect handshake then ciphertext; "
              "LDAP PDUs in cleartext here mean misconfiguration.",
   "hardening": "Valid PKI certs on all DCs, enforce validation on clients, "
               "TLS 1.2+, disable 389 simple binds entirely.",
   "scenario": "An app team pins LDAPS to one DC with validation off: one "
               "compromised DNS answer from credential theft — enforce PKI.",
   "memory_trick": "636 = 'six-three-six keeps directory traffic fixed' — LDAP with a lock.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 993, "service": "IMAPS", "full_name": "IMAP over TLS/SSL",
   "transport": "TCP", "category": "Email",
   "purpose": "Encrypted server-side mailbox access across all devices.",
   "how_it_works": "TLS from the first byte, then IMAP LOGIN/SELECT/FETCH — "
                   "folders, flags and search stay server-side and sync "
                   "everywhere.",
   "apps": ["Outlook", "Apple Mail", "Thunderbird", "Mobile mail apps"],
   "security": "Mailbox access without MFA is a phishing away; stolen "
              "sessions yield the entire mail history plus password resets.",
   "vulns": "Password-only logins, legacy TLS, malicious inbox rules added "
            "post-compromise, OAuth consent phishing.",
   "nmap": "nmap -sV -p 993 --script ssl-cert,imap-capabilities host reviews "
           "TLS and AUTH options.",
   "wireshark": "Filter tcp.port==993. Ciphertext only; bursts of FETCH from "
              "a new IP suggest mailbox siphoning.",
   "hardening": "Modern auth + MFA enforced, Conditional Access, alert on new "
               "inbox rules and impossible travel.",
   "scenario": "A VIP's mailbox adds a rule forwarding everything to Gmail: "
               "post-compromise persistence — kill sessions, remove rules.",
   "memory_trick": "993 = 'nine-nine-three, mail securely' — IMAP with armour.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 995, "service": "POP3S", "full_name": "POP3 over TLS/SSL",
   "transport": "TCP", "category": "Email",
   "purpose": "Encrypted POP3 downloads for single-device mail retrieval.",
   "how_it_works": "Implicit TLS on connect, then USER/PASS and RETR inside "
                   "the encrypted channel; mail still lands on the device.",
   "apps": ["Legacy clients with TLS", "Outlook POP-TLS mode"],
   "security": "Fixes the sniffing problem of 110 but keeps the data-sprawl "
              "problem: mail scattered on endpoints.",
   "vulns": "Weak device security hoarding mail, password-only auth, "
            "servers keeping 110 open beside 995.",
   "nmap": "nmap -sV -p 995 --script ssl-cert host — confirm TLS and that "
           "plain 110 is closed.",
   "wireshark": "Filter tcp.port==995. Handshake then ciphertext; large "
              "RETR-equivalent flows mark bulk downloads.",
   "hardening": "Prefer IMAPS; enforce MFA, device encryption, and close 110 "
               "so clients can't downgrade.",
   "scenario": "A contractor's laptop with 8 years of POP3S mail goes "
               "missing: remote-wipe and treat the archive as exposed.",
   "memory_trick": "995 = 'nine-nine-five keeps mail alive' — POP with a padlock.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 1433, "service": "MSSQL", "full_name": "Microsoft SQL Server",
   "transport": "TCP", "category": "Databases",
   "purpose": "Client access to Microsoft SQL Server databases (TDS protocol).",
   "how_it_works": "Tabular Data Stream handshake (pre-login, TLS option), "
                   "login with SQL or Windows auth, then batched queries and "
                   "rowsets; the Browser service on UDP 1434 names instances.",
   "apps": ["SQL Server", "ERP/CRM backends", ".NET applications"],
   "security": "Database of record for many firms; sa brute force and SQL "
              "injection both land here; xp_cmdshell turns SQL into OS command.",
   "vulns": "sa with weak/blank password, internet exposure, xp_cmdshell and "
            "CLR abuse, unpatched RCE, verbose error messages.",
   "nmap": "nmap -sV -p 1433 host; --script ms-sql-info,ms-sql-brute audits "
           "on your own servers only.",
   "wireshark": "Filter tcp.port==1433. Without TLS, logins and queries are "
              "readable; watch for xp_ calls and bulk SELECTs.",
   "hardening": "Private subnets, Windows auth preferred, disable sa and "
               "xp_cmdshell, TLS enforced, audit privileged queries.",
   "scenario": "Web app suddenly runs xp_cmdshell via 1433: SQL injection "
               "went systemic — isolate DB and web tier, review all jobs.",
   "memory_trick": "1433 = 'fourteen-thirty-three, where the tables be'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 1521, "service": "Oracle DB", "full_name": "Oracle Database Listener",
   "transport": "TCP", "category": "Databases",
   "purpose": "Entry point to Oracle databases via the TNS listener.",
   "how_it_works": "Client sends a TNS CONNECT packet naming the service; "
                   "the listener forks a server process, authentication "
                   "follows, then SQL*Net carries queries.",
   "apps": ["Oracle Database", "SAP on Oracle", "Banking cores"],
   "security": "Default accounts (SYSTEM/SYS) and listener misconfig have "
              "decades of exploit history; data is usually regulated.",
   "vulns": "Default/weak DB passwords, listener without a password, TNS "
            "poisoning (registration redirect), unpatched CPU gaps.",
   "nmap": "nmap -sV -p 1521 --script oracle-sid-brute,oracle-enum-users "
           "against your own estate only.",
   "wireshark": "Filter tcp.port==1521. CONNECT descriptors name SIDs and "
              "hosts — attacker SID-bruteforcing is unmistakable.",
   "hardening": "Listener password + ADMIN_RESTRICTIONS, strong unique "
               "accounts, valid-node checking, quarterly CPU patching.",
   "scenario": "SID brute force from a compromised app server: the DB is the "
               "target — block, rotate, and check DBA audit trails.",
   "memory_trick": "1521 = 'fifteen-twenty-one, Oracle's gate for everyone'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 5432, "service": "PostgreSQL", "full_name": "PostgreSQL Database Protocol",
   "transport": "TCP", "category": "Databases",
   "purpose": "Client access to PostgreSQL databases.",
   "how_it_works": "Startup packet names user/database, server negotiates "
                   "auth (trust, md5, SCRAM, cert), then the extended query "
                   "protocol streams SQL and rows (TLS optional but expected).",
   "apps": ["PostgreSQL", "SaaS backends", "Analytics stacks"],
   "security": "trust auth and weak passwords still appear in the wild; "
              "superuser + COPY TO PROGRAM equals OS command execution.",
   "vulns": "trust/md5 auth, internet exposure, over-powerful roles, "
            "unpatched extensions, leaked connection strings in repos.",
   "nmap": "nmap -sV -p 5432 host — banner confirms; brute-force only your "
           "own with hydra/medusa under approval.",
   "wireshark": "Filter tcp.port==5432. Without sslmode=require, startup "
              "credentials and queries are visible.",
   "hardening": "SCRAM-SHA-256 + TLS required, pg_hba least-access, no "
               "superuser for apps, connection strings in vaults.",
   "scenario": "A postgres superuser connection string in a public repo: "
               "rotate immediately and check pg_stat_activity history.",
   "memory_trick": "5432 = 'five-four-three-two, the elephant's door to you'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 5900, "service": "VNC", "full_name": "Virtual Network Computing",
   "transport": "TCP", "category": "Remote access",
   "purpose": "Cross-platform graphical remote desktop (RFB protocol).",
   "how_it_works": "Version handshake, security-type negotiation (often weak "
                   "VNC password or none), then framebuffer rectangles stream "
                   "screen updates to the viewer.",
   "apps": ["TightVNC", "RealVNC", "KVM consoles", "Jump-box screens"],
   "security": "Classic VNC auth caps at 8 characters and many deployments "
              "run with NO password and NO encryption.",
   "vulns": "No-auth VNC, 8-char passwords, cleartext sessions, internet "
            "exposure, unpatched viewers/servers.",
   "nmap": "nmap -sV -p 5900 --script vnc-info,realvnc-auth-bypass host "
           "checks auth posture on your own kit.",
   "wireshark": "Filter tcp.port==5900. Without tunnelling, keystrokes and "
              "screen content are observable.",
   "hardening": "Never expose: bind localhost + SSH/VPN tunnel, strong unique "
               "passwords, modern VNC with TLS where available.",
   "scenario": "Shodan-style scan finds your wiring-closet PC on 5900 with no "
               "auth: anyone could watch the admin — tunnel or remove it.",
   "memory_trick": "5900 = 'five-nine-double-oh, see the screen from afar'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 6379, "service": "Redis", "full_name": "Remote Dictionary Server",
   "transport": "TCP", "category": "Databases",
   "purpose": "In-memory cache, queue and real-time data store (RESP protocol).",
   "how_it_works": "Clients send simple inline or RESP-array commands "
                   "(GET/SET/PUBLISH); single-threaded event loop answers in "
                   "microseconds; optional AUTH and TLS.",
   "apps": ["Session caches", "Leaderboards", "Job queues", "Rate limiters"],
   "security": "Historically NO auth by default: exposed Redis means data "
              "theft plus config-rewrite and module-load RCE paths.",
   "vulns": "Unauthenticated exposure, weak requirepass, dangerous commands "
            "(FLUSHALL, CONFIG, MODULE), internet-facing replication.",
   "nmap": "nmap -p 6379 --script redis-info host proves anonymous access "
           "on your own systems.",
   "wireshark": "Filter tcp.port==6379. RESP commands and values are "
              "cleartext without TLS — session tokens included.",
   "hardening": "Bind localhost/private only, strong AUTH + TLS, rename or "
               "disable dangerous commands, firewall 6379 everywhere.",
   "scenario": "Crypto-miner keys appear in your cache: exposed Redis was "
               "the door — rebuild, AUTH+TLS, and audit every keyspace.",
   "memory_trick": "6379 = 'six-three-seven-nine, cache in double-quick time'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 8080, "service": "HTTP Alt", "full_name": "Alternative HTTP",
   "transport": "TCP", "category": "Web",
   "purpose": "Everyday alternate web port: proxies, app servers, admin panels.",
   "how_it_works": "Plain HTTP semantics on a non-standard port — same verbs, "
                   "headers and status codes; often the 'internal' twin of a "
                   "port-80 service with fewer controls.",
   "apps": ["Tomcat/Jenkins", "Proxies", "Dev servers", "Router admin pages"],
   "security": "Shadow admin surface: build tools, consoles and debug pages "
              "with default creds and no WAF.",
   "vulns": "Default credentials (Jenkins/Tomcat), exposed management APIs, "
            "missing TLS, forgotten staging apps.",
   "nmap": "nmap -sV -p 8080 host; fingerprint the Server header, then run "
           "http-* scripts suited to the product.",
   "wireshark": "Filter tcp.port==8080. Same HTTP analysis as port 80 — "
              "watch for basic-auth and session cookies.",
   "hardening": "Inventory every 8080 listener, kill or gate admin UIs "
               "(VPN + MFA), TLS-terminate, patch app servers.",
   "scenario": "Jenkins on 8080 with no auth builds from the internet: "
               "remote-code-execution-as-a-service — gate it today.",
   "memory_trick": "8080 = 'eighty-eighty, the web's understudy'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 8443, "service": "HTTPS Alt", "full_name": "Alternative HTTPS",
   "transport": "TCP", "category": "Web",
   "purpose": "Encrypted alternate web port: admin consoles, APIs, appliances.",
   "how_it_works": "HTTPS semantics on 8443: TLS handshake with (often "
                   "self-signed) appliance certs, then the app over HTTP "
                   "inside — firewalls, VPN portals and controllers live here.",
   "apps": ["Firewall/VPN portals", "vCenter", "Unifi", "App admin consoles"],
   "security": "Keys to the infrastructure wearing a browser UI: VPN portals "
              "and firewall admins are prime targets.",
   "vulns": "Default appliance creds, unpatched portal RCEs, expired "
            "self-signed certs hiding MITM, MFA not enforced.",
   "nmap": "nmap -sV -p 8443 --script ssl-cert,http-title host identifies "
           "the appliance and its cert health.",
   "wireshark": "Filter tcp.port==8443. Verify strong TLS; login bursts from "
              "new ASNs indicate portal brute force.",
   "hardening": "Patch appliances fast, MFA on every portal, allowlist admin "
               "IPs, replace default certs with PKI ones.",
   "scenario": "Your firewall portal on 8443 runs a CVE with public exploit: "
               "assume attempted breach — patch, review admin logs, rotate.",
   "memory_trick": "8443 = 'eighty-four-forty-three, the secure back door'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 27017, "service": "MongoDB", "full_name": "MongoDB Wire Protocol",
   "transport": "TCP", "category": "Databases",
   "purpose": "Client access to MongoDB document databases.",
   "how_it_works": "Drivers open persistent TCP connections, authenticate "
                   "(SCRAM, x.509, OIDC), then exchange OP_MSG/BSON queries, "
                   "writes and aggregation pipelines.",
   "apps": ["MongoDB Atlas/self-hosted", "Content platforms", "IoT ingestion"],
   "security": "Years of default-no-auth installs produced mass ransomware "
              "wipings ('your data is backed up, pay up').",
   "vulns": "No-auth exposure, weak SCRAM passwords, unencrypted replica "
            "traffic, over-broad roles, SSRF-reachable instances.",
   "nmap": "nmap -sV -p 27017 --script mongodb-info,mongodb-databases host "
           "on your own estate only.",
   "wireshark": "Filter tcp.port==27017. Without TLS, BSON documents and "
              "queries are readable in captures.",
   "hardening": "Auth + TLS + bind_ip private, least-privilege roles, "
               "encrypted backups, network peering over public IPs.",
   "scenario": "A 'PLEASE_READ' database appears with your collections "
               "dropped: no-auth exposure was ransomed — restore, lock down.",
   "memory_trick": "27017 = 'twenty-seven-oh-seventeen, documents on the scene'.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 49, "service": "TACACS+", "full_name": "Terminal Access Controller Access-Control System Plus",
   "transport": "TCP", "category": "Authentication",
   "purpose": "Centralised device administration: AAA for routers, switches and firewalls.",
   "how_it_works": "Network devices forward admin logins to the TACACS+ "
                   "server, which authenticates, authorises each command, and "
                   "accounts every session — the full payload (not just the "
                   "password) is obfuscated with the shared secret.",
   "apps": ["Cisco ISE", "Aruba ClearPass", "Tac_plus daemons"],
   "security": "Who-can-type-what on every network box: compromise means "
              "silent command authorisation for attackers.",
   "vulns": "Weak shared secrets, single server (no failover), over-broad "
            "command sets, unencrypted legacy TACACS/XE mixed in.",
   "nmap": "nmap -sV -p 49 host — confirm reachability only from your device "
           "management subnets.",
   "wireshark": "Filter tcp.port==49. With the secret unknown, bodies are "
              "opaque — analyse who talks to the server, not what.",
   "hardening": "Long unique secrets per device group, redundant servers, "
               "least-privilege command sets, full accounting to SIEM.",
   "scenario": "A switch keeps authorising 'conf t' for a leaver's account: "
               "stale TACACS+ user — deprovision and diff the accounting log.",
   "memory_trick": "49 = 'four-nine, admins online' — the network's bouncer.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 500, "service": "IKE", "full_name": "Internet Key Exchange (ISAKMP)",
   "transport": "UDP", "category": "VPN",
   "purpose": "Negotiates IPsec VPN tunnels: authentication plus session keys.",
   "how_it_works": "Peers exchange proposals (ciphers, DH groups), "
                   "authenticate (pre-shared key or certificates), run "
                   "Diffie-Hellman, then derive the ESP/AH keys; NAT-T moves "
                   "the flow to UDP 4500 when NAT is detected.",
   "apps": ["Site-to-site VPNs", "Remote-access IPsec", "Cloud interconnects"],
   "security": "Weak PSKs and aggressive mode (IKEv1) leak hashes for "
              "offline cracking; the tunnel's strength starts here.",
   "vulns": "Aggressive-mode PSK cracking, weak DH groups, expired certs, "
            "downgrade to IKEv1, unauthenticated informational spam.",
   "nmap": "nmap -sU -p 500 --script ike-version host fingerprints the "
           "gateway and its supported transforms.",
   "wireshark": "Filter udp.port==500. Confirm IKEv2, strong groups (19+) "
              "and cert auth; aggressive-mode v1 is a finding.",
   "hardening": "IKEv2 only, certificates over PSKs, strong DH groups, "
               "DPD + rekey timers, log every phase-1 failure.",
   "scenario": "Phase-1 failures spike from one peer at 3am: PSK guessing or "
               "a stale config — block, rotate, verify the peer.",
   "memory_trick": "500 = 'five-double-oh starts the secret flow' — keys first.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 1194, "service": "OpenVPN", "full_name": "OpenVPN Default Port",
   "transport": "TCP+UDP", "category": "VPN",
   "purpose": "Default port for OpenVPN tunnels (UDP preferred, TCP fallback).",
   "how_it_works": "TLS handshake authenticates client and server "
                   "(certificates or PSK), negotiates data-channel keys, then "
                   "encrypted tun/tap traffic flows; tls-auth/crypt adds an "
                   "HMAC pre-filter against scans.",
   "apps": ["OpenVPN servers", "pfSense/OPNsense", "Commercial VPN providers"],
   "security": "Exposed management of remote access: weak auth or old TLS "
              "turns your VPN into the attacker's front door.",
   "vulns": "Password-only auth, outdated OpenSSL/TLS, missing tls-crypt, "
            "client-config pushes an attacker could abuse.",
   "nmap": "nmap -sU -sV -p 1194 host — with tls-crypt the port stays mute, "
           "which is the desired answer.",
   "wireshark": "Filter udp.port==1194 or tcp.port==1194. Expect TLS then "
              "opaque P_DATA; plaintext control suggests misconfig.",
   "hardening": "Certificates + MFA, tls-crypt, modern ciphers, separate "
               "CRL/OCSP, least-route pushes per client group.",
   "scenario": "A departed contractor's cert still connects: revoke, publish "
               "the CRL, and expire every stale client certificate.",
   "memory_trick": "1194 = 'eleven-ninety-four opens the tunnel door'.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 1723, "service": "PPTP", "full_name": "Point-to-Point Tunneling Protocol",
   "transport": "TCP", "category": "VPN (legacy)",
   "purpose": "Historic VPN control channel (data rides GRE protocol 47).",
   "how_it_works": "TCP control session negotiates the call, then GRE "
                   "encapsulates PPP frames — usually with MPPE encryption "
                   "keyed from MS-CHAPv2, which is broken.",
   "apps": ["Legacy Windows VPN", "Old routers", "Historic audit findings"],
   "security": "Cryptographically dead: MS-CHAPv2 cracks in hours, MPPE "
              "falls with it — treat PPTP as cleartext.",
   "vulns": "Crackable auth, weak MPPE, GRE firewall/NAT breakage, default "
            "configs left on for 'that one user'.",
   "nmap": "nmap -sV -p 1723 host — any answer on a modern estate is an "
           "instant decommission ticket.",
   "wireshark": "Filter tcp.port==1723 or gre. Credentials' hashes and MPPE "
              "traffic confirm the exposure.",
   "hardening": "Decommission: migrate to IKEv2/WireGuard/OpenVPN, then "
               "close 1723 and filter GRE at the edge.",
   "scenario": "Finance still dials the 2008 PPTP server: cut it over this "
               "week — every session is decryptable history.",
   "memory_trick": "1723 = 'seventeen-twenty-three, VPN history' — dead protocol walking.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 1812, "service": "RADIUS", "full_name": "Remote Authentication Dial-In User Service",
   "transport": "UDP", "category": "Authentication",
   "purpose": "Centralised network authentication: Wi-Fi, VPN and 802.1X decisions.",
   "how_it_works": "NAS devices send Access-Request (user, obfuscated "
                   "password, attributes); the server answers Accept/Reject/"
                   "Challenge; accounting flows separately to 1813.",
   "apps": ["WPA2/3-Enterprise Wi-Fi", "VPN gateways", "FreeRADIUS", "NPS"],
   "security": "Shared-secret obfuscation is not encryption; RADIUS over the "
              "open internet leaks credential material to observers.",
   "vulns": "Weak shared secrets, PAP inner methods, missing RadSec (TLS), "
            "rogue NAS endpoints, verbose reject messages.",
   "nmap": "nmap -sU -p 1812 host — test auth only with your own radtest "
           "credentials, never blind guessing.",
   "wireshark": "Filter udp.port==1812. Confirm EAP-TTLS/PEAP inner "
              "protection; bare PAP passwords are a finding.",
   "hardening": "RadSec/TLS between NAS and server, strong unique secrets, "
               "EAP-TLS where possible, full accounting retained.",
   "scenario": "Wi-Fi logins replayed from the car park: weak EAP method — "
               "move the SSID to EAP-TLS with client certs.",
   "memory_trick": "1812 = 'eighteen-twelve lets good users delve' in.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 2049, "service": "NFS", "full_name": "Network File System",
   "transport": "TCP+UDP", "category": "File sharing",
   "purpose": "Unix/Linux network file sharing (v4 is TCP-only and stateful).",
   "how_it_works": "Client mounts an exported path; file handles plus "
                   "UID/GID credentials authorise reads/writes; v4 adds "
                   "Kerberos security flavours and a single port.",
   "apps": ["Linux home dirs", "VM datastores", "Media/production shares"],
   "security": "Classic AUTH_SYS trusts client-claimed UIDs — root on any "
              "client is root on no_root_squash exports.",
   "vulns": "no_root_squash, world-readable exports (*), AUTH_SYS spoofing, "
            "v3 UDP exposure, showmount-revealed paths.",
   "nmap": "nmap -sV -p 2049 --script nfs-showmount,nfs-ls host lists "
           "exports on your own servers.",
   "wireshark": "Filter tcp.port==2049. Watch claimed UIDs and accessed "
              "handles; root UID from odd clients is the attack.",
   "hardening": "NFSv4 + Kerberos, root_squash everywhere, export to named "
               "hosts only, firewall 2049/111 to clients.",
   "scenario": "A web shell reads /etc/shadow via a mounted export: "
               "no_root_squash turned RCE into domain-wide file access.",
   "memory_trick": "2049 = 'twenty-forty-nine shares files fine' — Unix shares.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 5060, "service": "SIP", "full_name": "Session Initiation Protocol",
   "transport": "TCP+UDP", "category": "Voice/Video",
   "purpose": "Sets up and tears down voice/video calls (VoIP signalling).",
   "how_it_works": "REGISTER authenticates the endpoint; INVITE/200 OK/ACK "
                   "establish sessions with SDP describing the RTP media "
                   "streams; BYE ends them. SIPS/TLS moves to 5061.",
   "apps": ["IP PBXs", "VoIP phones", "Teams Direct Routing", "SIP trunks"],
   "security": "Toll fraud: REGISTER brute force turns your PBX into a "
              "free international call shop within hours.",
   "vulns": "Weak SIP credentials, unauthenticated INVITE, RTP eavesdropping "
            "without SRTP, enumeration via OPTIONS/REGISTER responses.",
   "nmap": "nmap -sU -sV -p 5060 --script sip-methods,sip-brute host audits "
           "your own PBX exposure.",
   "wireshark": "Filter sip. Failed REGISTER storms spell brute force; "
              "unexpected INVITEs to premium numbers spell fraud.",
   "hardening": "Strong unique SIP secrets, geo/fail2ban limits, SIPS+SRTP, "
               "disallow unauthenticated trunk calls.",
   "scenario": "A £9k weekend call bill to one country: SIP brute force won "
               "— lock the extension, rotate all secrets, cap destinations.",
   "memory_trick": "5060 = 'fifty-sixty rings the VoIP phone'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 5353, "service": "mDNS", "full_name": "Multicast DNS",
   "transport": "UDP", "category": "Discovery",
   "purpose": "Zero-config name resolution (.local) without a DNS server.",
   "how_it_works": "Hosts multicast queries to 224.0.0.251; the owner "
                   "answers with its IP — the magic behind AirPlay, printers "
                   "and .local hostnames.",
   "apps": ["Apple Bonjour", "Printers", "Chromecast", "IoT discovery"],
   "security": "LAN-wide trust with no authentication: spoofed answers "
              "redirect .local traffic (Evil Twin's quiet cousin).",
   "vulns": "mDNS spoofing/poisoning, device fingerprinting, info leakage "
            "across VLANs when multicast leaks.",
   "nmap": "nmap -sU -p 5353 --script dns-service-discovery host enumerates "
           "advertised services nearby.",
   "wireshark": "Filter udp.port==5353. Duplicate answers for one name, or "
              "answers from unexpected MACs, mean spoofing.",
   "hardening": "Filter multicast at VLAN edges, disable Bonjour where "
               "unneeded, prefer authenticated DNS-SD.",
   "scenario": "Print jobs land on an attacker's laptop named like the "
               "office printer: mDNS spoof — segment and verify.",
   "memory_trick": "5353 = 'five-three-five-three finds things near me'.",
   "risk": "medium", "port_note": NONSTANDARD_NOTE},
  {"port": 5672, "service": "AMQP", "full_name": "Advanced Message Queuing Protocol",
   "transport": "TCP", "category": "Messaging",
   "purpose": "Reliable application messaging: queues, routing and pub/sub.",
   "how_it_works": "Clients open connections, declare exchanges/queues, "
                   "publish with routing keys; the broker routes, persists "
                   "and acknowledges; TLS moves to 5671.",
   "apps": ["RabbitMQ", "Order pipelines", "Microservice buses"],
   "security": "Default guest/guest credentials are infamous; queues often "
              "carry PII, tokens and internal API traffic in cleartext.",
   "vulns": "Default credentials, open management UI (15672), cleartext "
            "payloads, overly broad vhost permissions.",
   "nmap": "nmap -sV -p 5672 host — then audit users/vhosts from the "
           "management UI on your own brokers.",
   "wireshark": "Filter tcp.port==5672. Without TLS, message bodies — "
              "orders, tokens, PII — are readable.",
   "hardening": "Unique credentials per app, TLS (5671), least-privilege "
               "vhosts, firewall the broker to app subnets.",
   "scenario": "Queue depth flatlines while orders vanish: a rogue consumer "
               "with guest creds is eating messages — rotate and ACL.",
   "memory_trick": "5672 = 'five-six-seven-two, messages queue for you'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 6443, "service": "K8s API", "full_name": "Kubernetes API Server",
   "transport": "TCP", "category": "Orchestration",
   "purpose": "Control plane API: every kubectl command and controller lands here.",
   "how_it_works": "HTTPS REST API with authentication (certs, tokens, OIDC) "
                   "and RBAC authorisation; etcd behind it holds all cluster "
                   "state including Secrets.",
   "apps": ["kubeadm/EKS/AKS/GKE control planes", "kubectl", "CI deployers"],
   "security": "Cluster-admin bearer tokens are a single header away from "
              "full control; exposed 6443 is a top cloud finding.",
   "vulns": "Internet exposure, overly broad RBAC, leaked service-account "
            "tokens, anonymous-auth left on, unpatched API RCEs.",
   "nmap": "nmap -sV -p 6443 --script ssl-cert host — then audit with "
           "kubectl auth can-i, never blind probing.",
   "wireshark": "Filter tcp.port==6443. TLS only; audit logs (not packets) "
              "reveal who did what.",
   "hardening": "Private API endpoint, OIDC + short-lived tokens, least "
               "RBAC, audit logging to SIEM, rotate SA tokens.",
   "scenario": "A leaked CI token lists Secrets cluster-wide: over-bound "
               "role — revoke, scope the role, rotate every secret.",
   "memory_trick": "6443 = 'sixty-four-forty-three rules the containers' sea.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
  {"port": 9092, "service": "Kafka", "full_name": "Apache Kafka Broker",
   "transport": "TCP", "category": "Messaging",
   "purpose": "Distributed event streaming: high-throughput ordered logs.",
   "how_it_works": "Producers append to partitioned topics; consumers pull "
                   "with offsets; ZooKeeper/KRaft coordinates; SASL + TLS "
                   "secure the plaintext binary protocol.",
   "apps": ["Event pipelines", "Clickstreams", "Fraud detection", "CDC feeds"],
   "security": "Classic no-auth default on internal listeners; topics carry "
              "everything from clicks to card tokens.",
   "vulns": "Anonymous PLAINTEXT listeners, no ACLs, JMX (9999) RCE "
            "alongside, ZooKeeper exposed with no auth.",
   "nmap": "nmap -sV -p 9092 host — confirm SASL/TLS from broker config, "
           "not just the open port.",
   "wireshark": "Filter tcp.port==9092. PLAINTEXT shows topic names and "
              "records; SASL_SSL should be opaque.",
   "hardening": "SASL_SSL listeners only, topic ACLs per principal, TLS "
               "everywhere, lock down ZooKeeper/KRaft + JMX.",
   "scenario": "A consumer group silently replays the payments topic: rogue "
               "reader — ACL topics and rotate broker credentials.",
   "memory_trick": "9092 = 'ninety-ninety-two streams events through'.",
   "risk": "high", "port_note": NONSTANDARD_NOTE},
  {"port": 11211, "service": "Memcached", "full_name": "Memcached Cache Protocol",
   "transport": "TCP+UDP", "category": "Caching",
   "purpose": "Simple high-speed distributed object cache (text protocol).",
   "how_it_works": "Clients SET/GET key-value blobs over a trivial text "
                   "protocol; consistent hashing spreads keys; no "
                   "authentication in the classic design (SASL bolted on).",
   "apps": ["Web session caches", "Django/Rails caching", "API rate stores"],
   "security": "No-auth + UDP = record-breaking DDoS amplification (1.7Tbps "
              "class) plus session/data theft when exposed.",
   "vulns": "Internet-exposed UDP, no auth, cache poisoning via spoofed "
            "writes, verbose stats leaking keys.",
   "nmap": "nmap -sU -sV -p 11211 --script memcached-info host — any stats "
           "answer from outside is a finding.",
   "wireshark": "Filter port 11211. Keys and values in cleartext; stats "
              "commands reveal hit rates and evictions.",
   "hardening": "Bind localhost, firewall UDP entirely, SASL + private "
               "network, treat cache as untrusted input.",
   "scenario": "Your IP sources a 500Gbps reflection flood: exposed memcached "
               "UDP — firewall it and check for poisoned sessions.",
   "memory_trick": "11211 = 'eleven-two-eleven, cache at scale heaven' — then firewall it.",
   "risk": "critical", "port_note": NONSTANDARD_NOTE},
]
