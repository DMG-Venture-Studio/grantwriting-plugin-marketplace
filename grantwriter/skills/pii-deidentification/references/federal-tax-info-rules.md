# Federal Tax Information Rules: IRS Publication 1075 Summary

This reference summarizes IRS Publication 1075 (Tax Information Security Guidelines for Federal, State and Local Agencies) as it applies to nonprofit organizations that receive Federal Tax Information under authorized disclosure agreements. It is not legal advice; consult the organization's legal counsel and its IRS Disclosure Officer for authoritative guidance.

---

## What is Federal Tax Information?

Federal Tax Information (FTI) is defined in Internal Revenue Code (IRC) §6103(b) as any "return" or "return information." This includes:

- Any tax return or amended return filed by a taxpayer.
- Any information contained on a return.
- Any information gathered or prepared by the IRS with respect to determining tax liability.
- Any information provided to the IRS by any person or collected by the IRS about any person.
- Any tax-related data received from the Social Security Administration (SSA) under an authorized disclosure, such as earnings data or benefit information shared under IRC §6103(l).

FTI does NOT include information that has been "stripped" of all taxpayer identifying information and cannot reasonably be linked to an individual — but the standard for what constitutes adequate stripping is stringent and is determined by the IRS, not by the receiving agency.

---

## Who Receives FTI?

Nonprofits and state/local agencies receive FTI under specific IRC §6103 subsections when they administer programs that require income verification or tax compliance data. Common channels relevant to nonprofits:

- **IRC §6103(l)(7)**: Disclosure to federal, state, and local agencies administering certain public benefit programs, including Medicaid, SNAP, and housing assistance. Community action agencies and nonprofit navigators that access income data through state benefit enrollment systems may be downstream recipients of FTI.
- **IRC §6103(l)(13)**: Disclosure to the Social Security Administration for Social Security and Medicare benefit purposes; downstream nonprofits running SSA-funded programs may receive this data.
- **VITA (Volunteer Income Tax Assistance)**: IRS-authorized VITA sites prepare tax returns and may access taxpayer information through IRS systems. VITA host organizations are subject to Publication 1075.
- **Income-verification programs**: Nonprofits operating programs that verify income for eligibility determination (e.g., affordable housing lotteries that use IRS income data through HUD-authorized channels) may receive FTI.

---

## Core Disclosure Rules under IRC §6103

IRC §6103(a) establishes the general rule: returns and return information are confidential and may not be disclosed by officers, employees, or agents of the United States or state agencies except as authorized by the Code.

Authorized disclosures are narrow and purpose-specific. Key points:

1. **Authorized use only**: FTI may only be used for the purpose for which it was authorized. If your organization received income data to determine SNAP eligibility, using that same data for grant-writing narrative purposes is an unauthorized use — even if the data is aggregate.

2. **Need-to-know access controls**: Access to FTI is restricted to employees who need it to perform their authorized functions. A grant writer does not have a need-to-know for FTI; the eligibility counselor does.

3. **No re-disclosure**: FTI may not be redisclosed to third parties (including AI tools, cloud services, or consultants) without explicit authorization under IRC §6103 or the applicable data-sharing agreement.

4. **No commingling with non-FTI data**: Best practice under Publication 1075 is to keep FTI in physically or logically separate systems from non-FTI program data to prevent inadvertent disclosure.

---

## IRS Publication 1075 Security Safeguard Requirements

Publication 1075 imposes a comprehensive set of security controls on any agency or entity receiving FTI. These controls are modeled on NIST SP 800-53. Key requirements:

### Physical Security
- Secure storage areas with controlled access.
- Locked cabinets or rooms for paper FTI.
- Visitor access logs and escort policies.

### Logical Access Controls
- Unique user IDs; no shared credentials.
- Multi-factor authentication for remote access.
- Minimum necessary access (role-based access control).
- Automatic session lock after 30 minutes of inactivity.

### Audit Logging and Monitoring
- Log all access to FTI systems (read, write, delete).
- Retain logs for a minimum of five years.
- Review logs for anomalous access patterns.

### Transmission Security
- Encrypt FTI in transit using TLS 1.2 or higher.
- Encrypt FTI at rest using AES-128 or higher.
- Prohibit transmission of FTI over public internet without encryption.

### Employee Awareness
- Annual security awareness training for all employees with access to FTI.
- Background checks for personnel with access.
- Signed confidentiality agreements.

### Contractor and Cloud Requirements
- Any contractor (including cloud service providers) that accesses or processes FTI must be listed in the data-sharing agreement and must comply with Publication 1075 safeguards.
- Cloud providers hosting FTI must meet FedRAMP authorization requirements or equivalent.
- **General-purpose commercial AI tools (including Claude, ChatGPT, and similar) are not authorized to process FTI** unless they hold specific IRS authorization under the applicable data-sharing agreement. No current general-purpose AI tool holds such authorization.

---

## Incident Reporting Requirements

Under Publication 1075, any suspected or confirmed unauthorized disclosure of FTI must be reported to the IRS within 24 hours of discovery. The reporting chain is:

1. The receiving agency's Disclosure Officer notifies the program office and legal counsel.
2. The Disclosure Officer notifies the IRS Office of Safeguards within 24 hours.
3. A full incident report, remediation plan, and corrective action documentation follows within 48 hours.

Failure to report promptly is itself a violation. Criminal penalties under IRC §7213 (unauthorized disclosure, up to five years imprisonment per count) and civil liability under IRC §7431 (minimum $1,000 per violation) apply to individuals who knowingly or negligently disclose FTI without authorization.

---

## Criminal and Civil Penalties

| Statute | Violation | Penalty |
|---|---|---|
| IRC §7213(a) | Unauthorized disclosure of FTI by federal or state employees | Felony; up to 5 years imprisonment + fine |
| IRC §7213A | Unauthorized inspection of returns or return information | Misdemeanor; up to 1 year imprisonment + fine |
| IRC §7431 | Civil action for unauthorized disclosure | Greater of $1,000 per act or actual damages + punitive damages in cases of willful or gross negligence |

These penalties apply to individuals, not just organizations. A grant writer who accesses FTI outside their authorized role and discloses it to an AI tool can face personal criminal liability.

---

## What Nonprofits Must Do

1. **Identify whether you hold FTI**: Review data-sharing agreements with federal and state agencies. If your organization accesses income verification data through any government system, you likely hold FTI.

2. **Segregate FTI from program data**: Maintain FTI in a separate, access-controlled system. Do not include FTI fields in general program data exports.

3. **Never pass FTI to AI tools**: This applies to all AI tools — even those with contractual commitments not to train on your data. Training commitments do not constitute IRS authorization.

4. **Use aggregate statistics for grant narratives**: Your program team should compute income-level statistics (e.g., "92% of households served earned below 60% AMI") through the authorized FTI system and provide only those pre-computed aggregates to grant writers.

5. **Complete the IRS safeguard self-assessment**: Agencies receiving FTI must complete an annual Publication 1075 safeguard review and submit it to the IRS Office of Safeguards.

---

## Relationship to This Skill

The `pii-deidentification` skill does not handle FTI. If a dataset contains FTI fields (tax return data, SSA-sourced earnings data, income data from government benefit systems), do not run `deidentify.py` on it. The `prohibited_data_detector.py` script scans for SSNs and ITINs (which are FTI-adjacent identifiers) and will abort processing if found. However, it cannot detect all FTI — income figures, benefit amounts, and earnings data do not have distinctive patterns that pattern-matching can reliably catch.

For grant-writing purposes involving income data: use only pre-computed aggregates from your authorized program data system, produced by staff with authorized FTI access, through an access-controlled internal workflow.
