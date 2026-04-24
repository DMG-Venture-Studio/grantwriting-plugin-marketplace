# HIPAA Safe Harbor De-identification

This reference covers the HIPAA Privacy Rule's de-identification standard, focusing on the Safe Harbor method — the approach most relevant to nonprofit grant-writing data pipelines.

---

## The Legal Framework

The HIPAA Privacy Rule, codified at 45 CFR §164.514, establishes two methods by which covered entities can satisfy the de-identification standard:

1. **Safe Harbor** (§164.514(b)): Remove all 18 specified identifier categories from the health information and have no actual knowledge that the residual information could be used to identify an individual.

2. **Expert Determination** (§164.514(a)): A person with appropriate knowledge of and experience with generally accepted statistical and scientific principles applies such principles to verify that the risk of identifying an individual is very small, and documents the methods and results.

Only information that has been de-identified under one of these two methods is no longer "protected health information" under HIPAA and is therefore not subject to the Privacy Rule's use and disclosure restrictions.

---

## The 18 HIPAA Safe Harbor Identifiers

The following 18 categories must be removed or generalized for Safe Harbor de-identification to apply. This list is verbatim from 45 CFR §164.514(b)(2)(i), with grant-writing-context guidance added for each.

1. **Names** — First name, last name, middle name, maiden name, suffix, prefix, and any other name by which the individual is known. *Grant-writing context*: Case stories and program narratives must use pseudonyms or role descriptions ("a 34-year-old mother of two") rather than real names. Even initials can be identifying in small program populations.

2. **Geographic data smaller than a state** — All geographic subdivisions smaller than a state, including street address, city, county, precinct, ZIP code, and their equivalent geocodes. Exception: the first three digits of a ZIP code may be retained *only if* the geographic unit formed by combining all ZIP codes with the same first three digits contains more than 20,000 people. ZIP codes with fewer than 20,000 people in the three-digit aggregate must be changed to 000. *Grant-writing context*: Funders often want to know service geography. Use ZIP3-level or county-level data in aggregate tables. Never include street addresses or specific ZIP codes in grant documents derived from PHI.

3. **Dates (except year) for individuals 90 or older** — All elements of dates (except year) directly related to an individual, including birth date, admission date, discharge date, date of death, and all ages over 89 and all elements of dates (including year) indicative of such age. Ages and elements of dates for individuals under 90 may be retained as-is. *Grant-writing context*: Service dates are among the most frequently requested data points in grant reports. De-identified datasets may retain the year of service but should shift or suppress the specific date. For population-level tables, aggregate to month/quarter rather than exact dates.

4. **Phone numbers** — Telephone numbers, fax numbers, and any other numeric identifiers associated with the individual's telephone service. *Grant-writing context*: Phone numbers rarely appear in grant narratives directly, but watch for them in raw data exports used to compute statistics. A column labeled "contact_phone" in a beneficiary file must be stripped before any analysis tool touches the dataset.

5. **Fax numbers** — (included in phone numbers above; listed separately in the Rule). *Grant-writing context*: Fax numbers are obsolete in most program contexts but may appear in older records or referral documentation. Treat identically to phone numbers.

6. **Electronic mail addresses** — All email addresses associated with the individual. *Grant-writing context*: Email addresses are direct identifiers and must be removed before any beneficiary data enters an AI or analytics tool. Even organizational email domains can narrow down identity in small programs.

7. **Social Security numbers** — The full nine-digit SSN and any portion of it. *Grant-writing context*: SSNs appearing in program data most commonly arise from income-verification or benefit-enrollment workflows. The `prohibited_data_detector.py` script scans for SSN patterns and will abort processing if any are found. If your data legitimately requires SSN for program administration, maintain it in a strictly separate system that never connects to any grant-writing workflow.

8. **Medical record numbers** — Any number assigned by a covered entity to uniquely identify a patient. *Grant-writing context*: If your nonprofit partners with a hospital or clinic and receives referral data, patient ID numbers from the clinical partner are medical record numbers under HIPAA. Use your own program-assigned identifiers (like `subject_id` in the `pii-deidentification` skill) instead.

9. **Health plan beneficiary numbers** — Medicare numbers, Medicaid beneficiary IDs, and private insurer member IDs. *Grant-writing context*: Nonprofits that assist with Medicaid enrollment or benefits navigation may see these identifiers in client files. They must be stripped before any data export used for grant-writing analysis.

10. **Account numbers** — Financial account numbers linked to the individual. *Grant-writing context*: Rare in program data, but may appear in financial assistance programs (e.g., emergency rental assistance where bank account numbers are collected for direct deposit). Strip any account number columns before analysis.

11. **Certificate/license numbers** — Professional license numbers, driver's license numbers, and similar government-issued identifiers. *Grant-writing context*: Driver's license numbers sometimes appear in programs that serve people experiencing housing instability or that handle government ID documentation. Remove before analysis.

12. **Vehicle identifiers and serial numbers** — Including license plate numbers. *Grant-writing context*: Rarely present in typical nonprofit program data, but may appear in transportation assistance programs or programs serving people living in their vehicles.

13. **Device identifiers and serial numbers** — Including medical device serial numbers. *Grant-writing context*: May appear in programs that distribute assistive technology, hearing aids, or other medical equipment. The serial number of a distributed device can uniquely identify the recipient.

14. **Web universal resource locators (URLs)** — URLs associated with the individual. *Grant-writing context*: Personal website URLs, social media profile links, or personalized benefit portal URLs (which sometimes embed user IDs) must be stripped. These are uncommon in program CSVs but may appear in intake forms with open-ended fields.

15. **Internet Protocol (IP) address numbers** — All IP addresses associated with communications to or from the individual. *Grant-writing context*: IP addresses appear in digital service delivery logs (online counseling platforms, web-based program portals). If your program exports session logs for analysis, strip IP address columns.

16. **Biometric identifiers** — Including finger and voice prints. *Grant-writing context*: Uncommon in most nonprofit program data but may appear in programs using biometric check-in systems (some food bank or shelter management platforms). Strip before any analysis.

17. **Full-face photographs and any comparable images** — Images from which the individual's face is recognizable. *Grant-writing context*: Program photos used in grant applications must use consented images with proper release forms. De-identified datasets used for statistical analysis should never include image files of individuals.

18. **Any other unique identifying number, characteristic, or code** — This catch-all covers combinations of data that, while individually innocuous, could together identify an individual. *Grant-writing context*: This is the most important category for small-population programs. A combination of ZIP3, age bucket, gender, service type, and outcome may uniquely identify an individual in a program that serves 30 people. The k-anonymity requirement (k≥10) in the `pii-deidentification` skill is designed specifically to address this catch-all risk.

---

## Expiration and Re-contact

De-identified information under Safe Harbor is no longer PHI and is therefore not subject to the HIPAA Privacy Rule. However:

- The de-identification is not permanent. If a covered entity later links the de-identified information back to the originating records (re-identification), the re-linked data becomes PHI again.
- Under §164.514(b)(2)(ii), the covered entity must have no actual knowledge that the remaining information can be used alone or in combination with other reasonably available information to identify an individual. "Reasonably available" includes publicly accessible data (census data, voter rolls, commercial databases).
- HIPAA does not prevent other laws (state health privacy laws, state genetic information laws, 42 CFR Part 2) from imposing additional obligations on ostensibly de-identified data.

---

## Safe Harbor vs. Expert Determination: Which to Use

### Safe Harbor is appropriate when:
- The dataset is small and well-structured (e.g., a single-program CSV with service dates, ZIP codes, diagnoses).
- The covered entity can mechanically verify that all 18 categories have been removed or generalized.
- Residual data fields are unlikely to be linkable to public records about the specific population.

### Expert Determination is required when:
- The dataset is large, multi-dimensional, or contains rare conditions or small subpopulations where Safe Harbor removal alone may not prevent re-identification.
- Statistical disclosure risk analysis is needed to demonstrate that the re-identification probability is "very small."
- The funder or institutional review board requires a signed statistical opinion.

### For most nonprofit grant-writing purposes:
Safe Harbor is the applicable standard. The `pii-deidentification` skill approximates Safe Harbor for the non-health-specific fields it handles (service dates, ZIP codes, demographics). It does NOT certify Safe Harbor compliance. For actual PHI-containing datasets, engage the organization's HIPAA Privacy Officer and, if needed, a qualified statistician.

---

## Geographic Data: The ZIP3 Rule in Detail

The HIPAA Safe Harbor rule on geography is nuanced:

- Remove all geographic data smaller than a state, **except** the first three digits of a ZIP code.
- Retain three-digit ZIP prefixes only when the total population of all ZIP codes sharing that prefix exceeds 20,000 people.
- ZIP prefixes 036, 692, 878, 059, 790, 879, 821, 361, 397, 556, 571, 692, 821, 632, 203, 556, 008, 895 (and others) fall below 20,000 and must be replaced with 000.

The `deidentify.py` script replaces the final two digits of a five-digit ZIP with `##` and retains the three-digit prefix. This approximates the Safe Harbor geographic rule but does not check population thresholds for the specific ZIP3 values in the dataset. For a strict Safe Harbor implementation, the covered entity's Privacy Officer must verify that each retained ZIP3 covers more than 20,000 people.

---

## Dates: The Year Retention Rule

Under Safe Harbor:
- All elements of dates directly related to individuals (admission dates, discharge dates, birth dates, service dates) must be removed, **except the year**.
- For individuals 90 years of age or older, even the year must be removed (or aggregated into a "90+" age category).

The `deidentify.py` script shifts dates by a per-subject deterministic offset (1–30 days) rather than truncating them to the year. This approach preserves temporal sequencing within a subject's record while obscuring the exact dates. It does NOT satisfy the HIPAA Safe Harbor date rule, which requires removal of all date elements except year. For true PHI, do not use `deidentify.py`.

---

## The "No Actual Knowledge" Requirement

Even after removing all 18 identifiers, Safe Harbor fails if the covered entity "has actual knowledge that the information could be used to identify an individual." This means:

- If a dataset contains records about a small, identifiable population (e.g., the 3 people in a rural county who received a specific rare service), Safe Harbor removal of the 18 identifiers may be insufficient. Expert Determination is required.
- The "reasonably available" combination test applies: an adversary with access to public voter rolls, news articles, or social media could potentially re-identify individuals even from a dataset that has passed formal Safe Harbor checks.

K-anonymity with k=10 is a commonly applied heuristic to address this residual risk. It does not constitute legal Safe Harbor certification, but it is consistent with the statistical reasoning underlying Expert Determination and with Ford Foundation/UpMetrics practice of filtering visualizations to groups of at least 10.

---

## Safe Harbor vs. Expert Determination: Deeper Tradeoffs

### When Safe Harbor Is Sufficient

Safe Harbor is a mechanical checklist: remove the 18 categories and confirm no actual knowledge of re-identifiability. Its advantages are:

- **No statistician required.** Any competent data steward can verify that columns have been removed.
- **Audit trail is straightforward.** A `deidentification_log.json` documenting which fields were dropped and which were generalized is sufficient documentation.
- **Widely accepted by funders.** Most foundation grant reports and government program reports that require de-identified data are satisfied by Safe Harbor compliance.

Safe Harbor is the right choice for the typical nonprofit grant-writing use case: a well-structured CSV of program service records where all 18 identifier categories are clearly mapped to specific columns that can be dropped or generalized.

### When Expert Determination Makes Sense

Expert Determination requires a qualified statistician to analyze the re-identification risk of the residual dataset and produce a written opinion that the risk is "very small." It is more expensive and slower than Safe Harbor, but it offers a meaningful advantage in specific situations:

- **Rare conditions or rare subpopulations.** If your program serves people with a specific rare diagnosis, condition, or circumstance (e.g., a very rare genetic disorder, a highly specific immigration status), removing the 18 Safe Harbor identifiers may not be sufficient because the remaining clinical or demographic data itself is nearly unique. Expert Determination can quantify the actual risk and identify which additional fields need suppression or generalization.
- **Small geographic areas.** If your program operates in a single rural county with a small total population, ZIP3-level geographic generalization may still leave records quasi-identifiable. A statistician can compute population-level re-identification probability and recommend whether county-level or state-level suppression is needed.
- **High-profile or sensitive populations.** Programs serving public figures, people in visible community roles, or populations subject to discrimination or criminalization (e.g., undocumented individuals, people with substance use disorders) face elevated re-identification risk because adversaries are more motivated and more data about these individuals may be publicly available. Expert Determination provides a defensible risk assessment for these situations.
- **Funder or IRB requirement.** Some federal funders and institutional review boards explicitly require Expert Determination for datasets shared with researchers or used in publications. Check the funder's data requirements before assuming Safe Harbor is sufficient.

### Expert Determination for Nonprofits: Practical Considerations

Most small and mid-size nonprofits do not have in-house statisticians with HIPAA de-identification expertise. Options include:

- **University partnerships.** Schools of public health and biostatistics departments sometimes provide de-identification services to community organizations as part of community-engaged research programs.
- **Health information management consultants.** Certified Health Data Analysts (CHDAs) and health information management consultants with HIPAA privacy specialization can perform Expert Determination analyses.
- **State health department technical assistance.** Some state health departments offer data governance technical assistance to nonprofit partners, including de-identification review.

Expert Determination is not required for the typical `pii-deidentification` skill workflow. It is relevant when your program's data involves PHI from a covered-entity context and the Safe Harbor checklist alone does not provide sufficient re-identification protection.

---

## Frequently Asked Questions

**Q: Can we use de-identified case stories from our substance-abuse program in a grant narrative?**

A: Substance abuse treatment records are subject to 42 CFR Part 2, which imposes confidentiality requirements that are stricter than HIPAA. Under 42 CFR Part 2, even de-identified information may only be disclosed in ways consistent with the regulation's requirements. The safest approach for substance-abuse program narratives is to use fully fictional composite case stories — stories that are representative of real client experiences but are not derived from any specific individual's records — rather than de-identified accounts of actual client cases. If you use actual client experiences, obtain written consent from the specific client using a 42 CFR Part 2-compliant authorization form, and have the consent and the narrative reviewed by legal counsel before submission.

**Q: Our program is not a HIPAA covered entity. Do we still need to follow Safe Harbor?**

A: HIPAA Safe Harbor is a legal requirement only for covered entities (health plans, healthcare clearinghouses, and healthcare providers) and their business associates. If your nonprofit is not a covered entity and does not act as a business associate to one, HIPAA Safe Harbor is not a legal obligation. However, Safe Harbor is also a widely recognized best practice for protecting individual privacy in any health-related dataset, and many funders require it contractually regardless of HIPAA status. The `pii-deidentification` skill uses Safe Harbor as a de-identification standard because it is a well-defined, auditable framework — not because all users are legally required to comply with HIPAA.

**Q: We have consent forms that authorize us to use client data in grant applications. Does consent eliminate the need for de-identification?**

A: Consent is valuable but does not eliminate best-practice de-identification requirements. Even with consent, feeding individually identifiable client data into an AI tool creates re-disclosure risks that the consent form likely did not specifically anticipate or authorize. Additionally, many funders' data use policies prohibit submission of individually identifiable beneficiary data regardless of client consent. The recommended approach is: collect consent for using client information in program communications and reports, and then de-identify data before it enters any AI or analytics workflow, treating de-identification as an independent layer of protection rather than a substitute for consent or vice versa.

**Q: What is k-anonymity and why does the skill use k=10?**

A: K-anonymity is a property of a dataset: a dataset satisfies k-anonymity with respect to a set of quasi-identifiers if every combination of quasi-identifier values appears in at least k rows. If k=10, no individual record can be singled out from a group of fewer than 10 people sharing the same quasi-identifier combination. K=10 is a commonly cited threshold in health data governance — the Ford Foundation, UpMetrics, and several state health departments use it as a minimum for releasing or visualizing sub-group statistics. It is not a HIPAA Safe Harbor requirement (Safe Harbor is a categorical removal standard, not a statistical threshold), but it is consistent with the risk-reduction logic underlying Expert Determination and provides a meaningful practical safeguard against re-identification in small-population program data.

---

## Practical Checklist for Nonprofit Programs

Before presenting any dataset to the `pii-deidentification` skill, verify:

- [ ] The dataset does NOT contain diagnoses, treatment records, medication names, mental health notes, or substance use records (these are PHI if from a covered entity).
- [ ] The dataset does NOT contain health plan member IDs or Medicaid beneficiary numbers.
- [ ] All direct identifiers (names, emails, phone numbers, addresses, SSNs, DOBs) are present only in columns that `deidentify.py` will drop.
- [ ] The dataset is NOT maintained by a HIPAA-covered entity in connection with providing healthcare services.

If any checkbox cannot be checked, route to the HIPAA Privacy Officer before proceeding.
