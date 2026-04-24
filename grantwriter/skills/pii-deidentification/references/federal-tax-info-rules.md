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

---

## IRS Publication 1075 Safeguard Procedures Report

Any agency or organization that receives FTI under an IRC §6103 disclosure authorization is required to complete a Safeguard Procedures Report (SPR) and submit it to the IRS Office of Safeguards. The SPR documents how the receiving organization:

- Controls access to FTI (logical and physical controls).
- Monitors and logs access to FTI systems.
- Trains employees who handle FTI.
- Manages contractors and cloud service providers that may touch FTI.
- Responds to incidents involving potential unauthorized disclosure.
- Destroys FTI when no longer needed for the authorized purpose.

The SPR is not a one-time submission. It must be updated whenever there is a material change to the organization's FTI systems, security architecture, or key personnel, and a full review must be submitted on the schedule specified in the data-sharing agreement (typically annually or biennially).

### The Office of Safeguards

The IRS Office of Safeguards is the IRS unit responsible for overseeing compliance with Publication 1075 by all entities that receive FTI. Its responsibilities include:

- Reviewing and approving Safeguard Procedures Reports.
- Conducting on-site safeguard reviews (audits) of receiving agencies and their contractors.
- Receiving and investigating incident reports.
- Issuing guidance on new technologies, cloud computing, and AI tools as they affect FTI safeguarding.

Organizations that receive FTI should designate a Disclosure Officer — a named individual responsible for the organization's relationship with the Office of Safeguards. The Disclosure Officer is the primary point of contact for incident reporting and safeguard reviews.

### Incident Reporting Timelines

Publication 1075 specifies strict timelines for reporting suspected or confirmed unauthorized disclosures of FTI:

- **Immediate**: Upon discovery of a suspected or confirmed incident, the discovering employee notifies the organization's Disclosure Officer.
- **Within 24 hours**: The Disclosure Officer notifies the IRS Office of Safeguards by phone and by email/electronic submission. An initial incident report is filed describing what is known at the time.
- **Within 48 hours**: A more complete incident report is submitted to the Office of Safeguards, including: a description of the FTI involved, the number of individuals affected (estimated), the cause of the disclosure, and the immediate containment actions taken.
- **Ongoing**: As the investigation develops, the Disclosure Officer provides updates to the Office of Safeguards and documents all corrective actions in the incident file.

The 24-hour clock starts at the moment of discovery, not at the moment the incident is fully characterized. If an employee suspects a disclosure but is not certain, the 24-hour reporting obligation is still triggered. Report first; investigate in parallel.

---

## Worked Example: FTI Leaking into a Grant Proposal

### Scenario

A community action agency administers a SNAP enrollment assistance program. As part of SNAP eligibility verification, the agency receives income data from the state human services department under an IRC §6103(l)(7) disclosure authorization. This data — which includes household income figures, number of dependents, and benefit amounts drawn from state tax records — is FTI.

A grant writer at the agency is preparing a proposal to a private foundation for continued funding of the SNAP enrollment program. She asks the eligibility team to send her "a quick summary of the households we served last year." The eligibility coordinator exports a spreadsheet from the FTI-connected eligibility system and emails it to the grant writer. The spreadsheet includes individual household income figures from the tax-record data.

The grant writer opens the spreadsheet, selects the income column, and pastes a summary into an AI drafting tool to help write the needs statement: "Our clients have median household incomes of $X, demonstrating acute need..."

### What Went Wrong

Three violations occurred:

1. **Unauthorized access by the grant writer**: The grant writer does not have a need-to-know for FTI. She is not an eligibility counselor performing authorized functions. Her access to the FTI-containing spreadsheet is itself an unauthorized disclosure under IRC §6103 — the eligibility coordinator disclosed FTI to an unauthorized person within the same organization.

2. **Unauthorized use**: Even if the grant writer had been an authorized user, using FTI to draft a grant narrative is outside the authorized purpose (SNAP eligibility determination).

3. **Re-disclosure to an AI tool**: Pasting FTI into an AI drafting tool is re-disclosure to an unauthorized third party — regardless of any contractual commitments the AI vendor may have about not training on user data. No general-purpose AI tool holds IRS authorization.

### Consequences

The Disclosure Officer is required to report this incident to the IRS Office of Safeguards within 24 hours of discovery. The agency faces a safeguard review. The state human services department, as the disclosing agency, is also notified. The data-sharing agreement may be suspended pending corrective action. Criminal referrals under IRC §7213 are possible for individuals involved.

### What Should Have Happened

The eligibility supervisor — with authorized FTI access — produces a pre-computed aggregate: "In FY2024, the program served 412 households with a median household income of $28,400 (based on verified eligibility data)." This number is documented in an internal program report produced within the authorized eligibility workflow. The grant writer receives only that single pre-computed figure — never the underlying individual records — and uses it in the narrative without accessing any FTI system.

---

## Frequently Asked Questions

**Q: Our finance team uses tax-return data for 990 preparation. Can we reference those figures in grant narratives?**

A: The 990 is a public document once filed, and figures that appear on the organization's own 990 are not FTI — they are the organization's own financial data. However, if your finance team accesses individual beneficiary tax-return data (for example, through a VITA program or an income-verification agreement with a government agency) to prepare the 990 or for any other purpose, that underlying individual tax-return data is FTI and may not be used for grant-writing purposes. The rule is about the source of the data: your organization's own financial statements and the organization's own 990 are not FTI. Beneficiary income and tax data that originates from IRS or SSA systems is FTI regardless of how it flows through your organization.

**Q: We operate a VITA site. Are we subject to Publication 1075?**

A: Yes. VITA host organizations are explicitly covered by Publication 1075. By operating a VITA site, your organization accesses IRS systems and prepares returns using taxpayer-provided information that the IRS treats as FTI once it enters the IRS processing environment. The IRS requires VITA sites to complete Publication 1075 safeguard training and to execute a VITA Partner Agreement that includes safeguard commitments. Grant writers at VITA host organizations should not have access to any taxpayer data, and pre-computed aggregates (total returns prepared, total refunds secured) must be drawn from authorized program reporting systems, not from individual return data.

**Q: Can we use anonymized client data from our income-verification system in grant proposals?**

A: FTI that has been "stripped of all taxpayer identifying information" and cannot reasonably be linked to an individual is outside the FTI definition — but the IRS sets the standard for what constitutes adequate stripping, and it is stringent. Simply removing names and SSNs from a dataset derived from tax records does not automatically take it outside the FTI definition. If the residual data (income levels, household composition, benefit amounts) is still linkable to individuals through other reasonably available information, it remains FTI. The safest approach is to use only pre-computed aggregates produced within the authorized system by authorized staff, rather than attempting to de-identify FTI for grant-writing purposes.
