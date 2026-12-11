# Security design and risk model

This is a defensive offline simulation, not a penetration test or live mining security system. No device discovery, external scanning or control-system commands are included.

## Risk prioritisation

For an open lab finding: `8 × criticality + 25 if KEV listed + 10 if known ransomware use + 15 if remote access and no MFA + 10 if backup not verified`. Maximum 100. High >=70; Medium >=45; Low otherwise. These weights are author-selected, not validated against real incidents. Missing KEV records mean not in loaded catalog, not safe. Dates do not influence score; they are shown for context. A remediation action requires confirmation of installed product/version, vendor advisory, business impact, change approval and safe maintenance window.

## Detection rules

- Failed login burst: five failed attempts within a rolling five minutes by the same lab user and asset; deduplicated while the burst persists.
- Success after failures: successful login after at least five failures within five minutes for the same lab user/asset.
- Privilege change: successful change event, review against authorised work.
- Backup failure: failure event; review backup job and recovery plan.

An alert is not proof of compromise. Simulated labels are hand-authored scenarios; no claims of real-world accuracy, precision or recall. UTC retained; display conversions can use Australia/Perth.

## OT and governance

Use ASD/ACSC's principles of OT cyber security and secure connectivity guidance: https://www.cyber.gov.au/publication/principles-of-operational-technology-cyber-security and https://www.cyber.gov.au/publication/secure-connectivity-principles-for-operational-technology . Safety first, segmented IT/OT boundaries, approved access, protected backups, controlled changes and accountable asset owners. Do not automatically patch PLCs or live OT equipment. The report's OT recommendations require validation by authorised OT personnel.

Data pipeline controls: read-only public collection; explicit schema validation; SQLite FK constraints; deterministic fixtures; input hashes; HTML escaping; no credentials; minimal CI permissions. Production controls not demonstrated: encrypted transport/storage across services, identity federation, private networking, security monitoring, backups, row-level policies, retention, and incident response approvals.
