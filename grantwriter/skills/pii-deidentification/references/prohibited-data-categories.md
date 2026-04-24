# Prohibited Data Categories

This reference enumerates the data categories that the `pii-deidentification` skill REFUSES to process. Each category carries legal, regulatory, or contractual restrictions that no general-purpose de-identification pipeline can satisfy. When data in one of these categories arrives, route it to a human-only workflow. Do not run `deidentify.py` on it; do not pass it to any drafting, tone, or review skill.

---

## 1. HIPAA-Covered Protected Health Information (PHI)

### What it is

The Health Insurance Portability and Accountability Act (HIPAA) Privacy Rule (45 CFR Part 164) protects "protected health information" — any individually identifiable health information held or transmitted by a covered entity or its business associates. A "covered entity" includes health plans, healthcare clearinghouses, and healthcare providers that transmit health information electronically. Many nonprofit health clinics, behavioral health programs, HIV service organizations, and substance use treatment providers are covered entities.

PHI includes any of 18 identifier categories (see `references/hipaa-safe-harbor.md` for the full list) when combined with health data. Common examples in nonprofit grant contexts: diagnosis codes, treatment records, medication names linked to individuals, mental health session notes, substance use records, HIV status, reproductive health data.

### Why this skill does NOT process it

HIPAA de-identification requires either (a) Safe Harbor — the removal of all 18 specific identifier types — or (b) Expert Determination — a qualified statistician certifying that the risk of re-identification is very small. The Safe Harbor method is a strict, enumerated legal standard, not a heuristic. Automated pipelines can approximate it but cannot certify compliance. Expert Determination requires formal statistical analysis and a signed opinion.

A general-purpose k-anonymity pipeline operating on a CSV does not constitute HIPAA-compliant de-identification. Running such a pipeline on PHI-containing data does not relieve the covered entity of its obligations; it may constitute an unauthorized use or disclosure.

Additionally, HIPAA-covered data often carries the 42 CFR Part 2 overlay for substance use disorder records. Part 2 imposes stricter restrictions than HIPAA and prohibits re-disclosure without explicit patient consent. No automated tool is appropriate here.

### What to do instead

Engage the organization's HIPAA Privacy Officer. If the grant application requires aggregate health data, request pre-de-identified aggregate statistics from the clinical information system through a formal internal request. Never paste PHI into any AI tool, even one with a Business Associate Agreement (BAA). For grant narrative purposes, use only aggregate statistics (e.g., "847 unduplicated clients received behavioral health services") that your clinical team has already produced through a compliant process.

---

## 2. Federal Tax Information (FTI) under IRS Publication 1075

### What it is

Federal Tax Information is any return or return information received from the IRS or Social Security Administration under an authorized disclosure, as defined in IRC §6103. It includes income data from tax transcripts, Form 1040 data shared under an income-verification agreement, and earned income information obtained through programs authorized under IRC §6103(l). Nonprofits that administer VITA (Volunteer Income Tax Assistance), SNAP eligibility determination, or HUD-funded housing programs sometimes receive FTI.

### Why this skill does NOT process it

IRS Publication 1075 imposes comprehensive security and privacy safeguards on any system that receives FTI: physical security, logical access controls, audit logging, incident response, and employee background checks. Running FTI through a third-party AI model — even a contracted one — is not authorized under most disclosure agreements unless the vendor has passed an IRS security review. The disclosure agreement is specific to the authorizing use; passing FTI to a grant-writing tool is outside the scope of that authorization.

Violations carry criminal penalties under IRC §7213 (unauthorized disclosure, felony) and §7213A (unauthorized inspection, misdemeanor), and civil liability under §7431. A data-security incident involving FTI triggers mandatory reporting to the IRS within 24 hours under Publication 1075 incident reporting procedures.

### What to do instead

Use only aggregate statistics that your program team has already computed through compliant internal processes. If you must demonstrate income-level eligibility in a grant narrative, reference program-level data ("87% of households served earned below 80% AMI") produced by your data team without exposing individual records to any AI tool.

---

## 3. FAFSA-Derived Data under the Higher Education Act Title IV

### What it is

FAFSA (Free Application for Federal Student Aid) data is collected by the Department of Education and shared with institutions and state agencies under strict restrictions in the Higher Education Act (HEA) Title IV, 20 U.S.C. §1232g and related regulations. Nonprofits that administer scholarship programs, college access programs, or financial aid counseling sometimes receive FAFSA data about the students they serve.

The Department of Education's Electronic Announcement (Nov. 7, 2024, updated Sept. 30, 2025) is explicit: FAFSA data "may only be used to determine an applicant's need for aid and to administer the aid." Using it for grant-writing purposes — even in aggregate — is outside the authorized use unless the organization has a separate data-sharing agreement with the Department for that purpose.

### Why this skill does NOT process it

The authorized uses of FAFSA data are narrowly defined. Processing it through a de-identification pipeline for grant-writing purposes is not among them. Sharing FAFSA data with any third-party tool — even de-identified — could constitute an unauthorized disclosure under HEA Title IV. Student financial information also carries FERPA protections (see below) if the student is enrolled at a covered educational institution.

### What to do instead

Use only program-level outcome statistics produced by your internal data team that do not contain or derive from individual FAFSA records. If aggregate statistics are needed, have your data team compute them from FAFSA-authorized internal reports through an access-controlled internal process, then provide the resulting aggregate numbers to grant writers.

---

## 4. FERPA-Protected Student Education Records

### What it is

The Family Educational Rights and Privacy Act (FERPA), 20 U.S.C. §1232g, protects the privacy of student education records. It applies to educational agencies and institutions that receive federal funding. Nonprofits that operate after-school programs, early childhood programs, tutoring services, or college-access programs in partnership with covered schools sometimes receive or maintain education records.

Education records include grades, transcripts, enrollment records, disciplinary records, and any personally identifiable information linked to a student. FERPA's definition of personally identifiable information is broad: it includes the student's name, parent's name, address, a personal identifier like a student ID, indirect identifiers that could reasonably be linked to the student, and information requested by a person who the educational agency reasonably believes knows the student's identity.

### Why this skill does NOT process it

FERPA restricts disclosure of education records to third parties without written consent. Running student records through a de-identification pipeline for grant purposes would require either written consent from the parent or eligible student, or a FERPA exception. None of the standard FERPA exceptions (school officials with legitimate educational interest, audit and evaluation, directory information) authorize passing student records to an AI tool for grant writing.

### What to do instead

Work exclusively with aggregated program statistics that have been computed through FERPA-compliant internal processes. If you need demographic breakdowns for a grant, use aggregate counts by category (e.g., "68% of students served were English Language Learners") that do not expose individual records.

---

## 5. COPPA-Covered Data about Children Under 13

### What it is

The Children's Online Privacy Protection Act (COPPA), 15 U.S.C. §6501 et seq., and its implementing Rule (16 CFR Part 312) restrict the collection, use, and disclosure of personal information from children under 13. Nonprofits running digital programs, youth apps, or online services directed at children are subject to COPPA if they are operators under the Rule's definitions.

Personal information under COPPA includes name, address, phone number, geolocation, photos and videos, and any persistent identifier. The COPPA Rule prohibits disclosing children's personal information to third parties without verifiable parental consent.

### Why this skill does NOT process it

Passing any personal information about children under 13 to an AI tool without verifiable parental consent is not compliant with COPPA. De-identification does not eliminate the compliance problem if the organization is a COPPA-covered operator — the act of disclosure to the AI tool is the violation, not the identifiability of the output.

### What to do instead

Use only aggregate program statistics for grant writing. If funder requirements demand disaggregated child-level data (unusual), consult legal counsel before proceeding.

---

## 6. California CCPA and Related State Privacy Laws

### What it is

The California Consumer Privacy Act (CCPA), Cal. Civ. Code §1798.100 et seq., as amended by CPRA, gives California residents rights over their personal information. It applies to for-profit businesses meeting certain revenue or data-volume thresholds — most nonprofits are exempt from CCPA as nonprofits. However, California's other privacy laws (e.g., the Confidentiality of Medical Information Act, CMIA) may apply to California-based nonprofits handling health data independently of CCPA. Other states — Virginia (VCDPA), Colorado (CPA), Connecticut (CTDPA), Texas (TDPSA) — have enacted similar frameworks.

State laws are evolving rapidly. Consult counsel to determine which state statutes apply to your organization and data.

### Why this skill does NOT process it

Even where nonprofit exemptions exist under CCPA, other California and state statutes may impose obligations. The skill cannot determine which state laws apply to a specific dataset or organization. When in doubt, treat beneficiary data from any state as requiring the most restrictive applicable framework.

---

## 7. Illinois BIPA-Covered Biometric Data

### What it is

The Illinois Biometric Information Privacy Act (BIPA), 740 ILCS 14, restricts the collection, retention, disclosure, and destruction of biometric identifiers — retina or iris scans, fingerprints, voiceprints, face geometry, and biometric information derived from them. Nonprofits using attendance-tracking systems with facial recognition or fingerprint scanners (not uncommon in workforce training, after-school, or transitional housing programs) may possess BIPA-covered data.

### Why this skill does NOT process it

Biometric identifiers cannot be changed if compromised. BIPA imposes strict consent and contractual requirements before any disclosure. Running biometric data through any pipeline for grant purposes requires prior written consent and a compliant data-sharing agreement with the AI service provider. BIPA provides a private right of action with statutory damages of $1,000–$5,000 per violation, making non-compliance unusually high-risk.

### What to do instead

Do not include biometric data in any grant-writing data pipeline. Use only aggregate attendance counts.

---

## 8. ICE/DHS Law-Enforcement Sensitive Data

### What it is

Some nonprofits serving immigrant communities receive information about clients' immigration status, pending removal proceedings, or enforcement encounters. This information — whether from clients, from legal partners, or from government databases — is law-enforcement sensitive. In April 2026, the legal environment around immigration data sharing is especially volatile, with increased federal interest in accessing data held by service providers.

### Why this skill does NOT process it

Immigration status information, A-numbers, and enforcement-related records are among the highest-risk data categories for beneficiary safety. Re-identification of immigration-related data could expose individuals to life-altering legal consequences. The `prohibited_data_detector.py` script scans for A-numbers and will abort processing if found. But detection is conservative — it requires exact pattern matches and cannot detect all immigration-sensitive fields.

### What to do instead

Do not include any immigration status, A-numbers, or enforcement-related fields in any data submitted to any AI tool. If your grant narrative requires mention of immigration-status demographics, use only pre-aggregated statistics produced by your program team through an access-controlled process. Maintain a separate, access-restricted system for immigration-sensitive case data that is never connected to grant-writing workflows.

---

## Summary: Data Category Decision Tree

For any dataset before running `deidentify.py`, ask:

1. Does it contain health records from a covered entity or business associate? If yes: HIPAA route — human-only.
2. Does it contain data received from the IRS or SSA under an authorized disclosure? If yes: FTI route — human-only.
3. Does it contain FAFSA data received under a Title IV agreement? If yes: HEA route — human-only.
4. Does it contain student education records from a covered school? If yes: FERPA route — human-only.
5. Does it contain personal data about children under 13 from a COPPA-covered service? If yes: COPPA route — human-only.
6. Does it contain biometric identifiers? If yes: BIPA or analogous state law — human-only.
7. Does it contain immigration status or A-numbers? If yes: law-enforcement sensitive — human-only.
8. None of the above, and the data is standard nonprofit program-level beneficiary records (service dates, geographic data, demographic categories, service types, outcomes)? Proceed to `deidentify.py` with `prohibited_data_detector.py` as the first step.

When in doubt, treat the data as prohibited. The cost of over-caution is a delayed grant narrative. The cost of under-caution is a PII breach affecting vulnerable individuals.
