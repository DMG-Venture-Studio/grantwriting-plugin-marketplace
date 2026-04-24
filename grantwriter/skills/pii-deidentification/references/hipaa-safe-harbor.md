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

The following 18 categories must be removed or generalized for Safe Harbor de-identification to apply. This list is verbatim from 45 CFR §164.514(b)(2)(i):

1. **Names** — First name, last name, middle name, maiden name, suffix, prefix, and any other name by which the individual is known.

2. **Geographic data smaller than a state** — All geographic subdivisions smaller than a state, including street address, city, county, precinct, ZIP code, and their equivalent geocodes. Exception: the first three digits of a ZIP code may be retained *only if* the geographic unit formed by combining all ZIP codes with the same first three digits contains more than 20,000 people. ZIP codes with fewer than 20,000 people in the three-digit aggregate must be changed to 000.

3. **Dates (except year) for individuals 90 or older** — All elements of dates (except year) directly related to an individual, including birth date, admission date, discharge date, date of death, and all ages over 89 and all elements of dates (including year) indicative of such age. Ages and elements of dates for individuals under 90 may be retained as-is.

4. **Phone numbers** — Telephone numbers, fax numbers, and any other numeric identifiers associated with the individual's telephone service.

5. **Fax numbers** — (included in phone numbers above; listed separately in the Rule).

6. **Electronic mail addresses** — All email addresses associated with the individual.

7. **Social Security numbers** — The full nine-digit SSN and any portion of it.

8. **Medical record numbers** — Any number assigned by a covered entity to uniquely identify a patient.

9. **Health plan beneficiary numbers** — Medicare numbers, Medicaid beneficiary IDs, and private insurer member IDs.

10. **Account numbers** — Financial account numbers linked to the individual.

11. **Certificate/license numbers** — Professional license numbers, driver's license numbers, and similar government-issued identifiers.

12. **Vehicle identifiers and serial numbers** — Including license plate numbers.

13. **Device identifiers and serial numbers** — Including medical device serial numbers.

14. **Web universal resource locators (URLs)** — URLs associated with the individual.

15. **Internet Protocol (IP) address numbers** — All IP addresses associated with communications to or from the individual.

16. **Biometric identifiers** — Including finger and voice prints.

17. **Full-face photographs and any comparable images** — Images from which the individual's face is recognizable.

18. **Any other unique identifying number, characteristic, or code** — This catch-all covers combinations of data that, while individually innocuous, could together identify an individual.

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

## Practical Checklist for Nonprofit Programs

Before presenting any dataset to the `pii-deidentification` skill, verify:

- [ ] The dataset does NOT contain diagnoses, treatment records, medication names, mental health notes, or substance use records (these are PHI if from a covered entity).
- [ ] The dataset does NOT contain health plan member IDs or Medicaid beneficiary numbers.
- [ ] All direct identifiers (names, emails, phone numbers, addresses, SSNs, DOBs) are present only in columns that `deidentify.py` will drop.
- [ ] The dataset is NOT maintained by a HIPAA-covered entity in connection with providing healthcare services.

If any checkbox cannot be checked, route to the HIPAA Privacy Officer before proceeding.
