# SA funding routes for Digivasconnect — claims verified against live agency sites, 2026-11-12

Owner pasted a research summary. Every load-bearing claim was re-checked against the agencies' own
websites this session. Tagged VERIFIED / CORRECTED / UNVERIFIED per the lab evidence rule.

## Claim-by-claim

| pasted claim | verdict | what the live site actually says |
|---|---|---|
| "SEDA and SEFA merged into SEDFA, a central hub" | **VERIFIED (incomplete)** | sedfa.org.za: SEDFA established **1 October 2024** by merging **sefa + Seda + CBDA** (Co-operative Banks Development Agency). The pasted text omits CBDA. Registration number 20821, SOC Ltd, DSBD shareholder. |
| NEF "funding from R250,000 (iMbewu) for majority Black-owned" | **VERIFIED amount, CORRECTED nature** | nefcorp.co.za/products-services/imbewu-fund: "debt, quasi-equity and equity finance products with the funding threshold ranging from a **minimum of R250 000 to a maximum of R15 million**". These are **loans/equity — repayable or dilutive, NOT grants.** The pasted text placed it among "non-repayable grants"; it is not. |
| NYDA "R1,000 to R250,000, up to R100,000 for tech" | **CORRECTED** | nyda.gov/za/Products-Services/NYDA-Grant-Programme.html: cumulative **R200,000 lifetime cap** (R250,000 only for agricultural cooperatives); **annual turnover must not exceed R750,000**; applicants must be **18-35, SA citizen and resident**, and "**you must apply 3 months before you turn 35**". No R100,000 tech tier found. Grant is non-repayable. |
| NYDA funds prototyping | **VERIFIED AS AN EXCEPTION IN YOUR FAVOUR** | The NYDA exclusion list states funding is not available to "Require funding for **prototyping except for cell phone application development**". Mobile app development is the explicit carve-out — directly relevant to Digivasconnect. |
| SEDFA "Blended Finance / Micro-Finance for SMMEs" | **VERIFIED** | SEDFA publishes funding products incl. asset finance, bridging loan, amavulandlela funding scheme, pitch funding programme, technology programme. Applications via OneSEDFA / SMME Portal (systemsnew.sefa.org.za/SMMEPortal). |
| SEDFA "Technology programme" detail | **VERIFIED, quantified** | sedfa.org.za/technology-programme: "Technology Transfer Assistance Programme... providing small enterprises with a **grant to purchase equipment, machinery, and associated working capital to a maximum of 10.0% of the total capex amount**", plus incubation support. |
| TIA "Seed Fund/Grassroots R200,000-R650,000" | **UNVERIFIED** | tia.org.za reachable (200) but neither the funding page nor open-calls page stated those amounts this session. Do not quote these figures to anyone. |
| TIA "Technology Development Fund from R500,000" | **UNVERIFIED** | Same — no amount confirmed on the live pages fetched. |
| SPII (IDC/dtic) "50-75% matching grants" | **UNVERIFIED** | No SPII page fetched this session. |
| "The Innovator Trust / MTN-Vodacom-Telkom FutureMakers" | **UNVERIFIED** | Not checked. |
| "CSD at csd.gov.za" | **INCONCLUSIVE** | csd.gov.za and www.sita.co.za did not respond from this network (connect timeout). Absence of evidence is not evidence of absence — a blocked/geo-filtered site, not a dead one. Retry from a SA connection. |
| "eTenders at etenders.gov.za" | **VERIFIED LIVE** | etenders.gov.za returned 200 / 745 KB, "Home Page - eTenders Portal", with a login/search option. |
| "B-BBEE Sworn Affidavit free for EMEs under R10m turnover" | **UNVERIFIED** | Not checked against B-BBEE Act sector codes this session. |
| "SARS Tax Clearance Certificate" | **LIKELY OUTDATED — CHECK** | SARS moved to Tax Compliance Status (TCS) issued against a Tax PIN; a standalone "Tax Clearance Certificate" is generally no longer the artefact. Confirm with SARS/efiling before spending money on it. |

## The strategic fork this actually presents

Two different rails, and they need different positioning of the same business:

1. **Product / IP rail (non-repayable grants).** Requires framing the work as an innovation, not client services.
   The assets already in the lab that qualify: the branded Digivas Connect Android app (com.digivas.connect,
   built on aarch64 with AGP 9.1.1 / compileSdk 36) and the WhatsApp automation stack (bridge + salesbot +
   feed). SEDFA's Technology Programme (equipment grant up to 10% of capex) and TIA via an accredited
   incubator are the entry points.
2. **Procurement rail (no age, race or ownership gate).** Register the company on the CSD, then bid ICT RFQs
   on eTenders. It needs documents, not permission, and it is the only rail whose eligibility is not
   age/ownership/race-conditioned. RFQs under R1m are the realistic first tier.
3. **Private-sector rail — already built.** The advert + the loaded salesbot catalog
   (5 service packages, Digivasconnect (Pty) Ltd (reg 2026/025791/07) in the config). No gatekeepers at all.

## Recommended order for Digivasconnect

1. **Private sector now.** Post the advert, flip `replies_enabled` once admin_jids and real prices are set.
   Requires nothing from any government body.
2. **Documents in parallel:** CIPC certificate (have), company bank account (have, GoTyme), SARS tax
   compliance status, B-BBEE affidavit, and a 1-2 page proposal.
3. **CSD registration + eTenders watch** — free, no eligibility gate, first tier under R1m.
4. **NYDA only if age <= 32** (application 3 months before the 35th birthday) **and turnover under R750k**.
   Its mobile-app prototyping exception is a genuine, specific advantage.
5. **Product grants last**, because they need a positioned IP story and an accredited-incubator route; the
   app and automation stack are the assets to position.

## Hard gates to check before anyone applies
- Owner's age (NYDA 18-35, apply 3 months before turning 35).
- Ownership/B-BBEE profile (NEF iMbewu is for black-owned enterprises; it is debt/equity, not a grant).
- Turnover (NYDA excludes above R750,000 — which also caps how much this rail is ever worth: R200,000 lifetime).
- Province/incubator access (Propella - Eastern Cape, The Innovation Hub - Gauteng, etc.) — routes differ by province.


## Round 2 (2026-11-12) — TIA's ACTUAL eligibility criteria, and the pivot question

Owner asked: "what if the lab pivots to a more suitable criteria to apply for these?"
The answer required the real requirements, not the criteria's subject list. VERIFIED from
tia.org.za/application-checklist/ and /who-we-fund/ this session:

### What TIA actually requires (VERIFIED, from their own checklist page)
1. Applicant must be a **South African citizen or permanent resident with a valid SA ID**; OR
2. Existing **juristic persons must be registered with CIPC** (Companies and Intellectual Property
   Commission). Digivasconnect (Pty) Ltd, 2026/025791/07, satisfies this - VERIFIED from the CIPC letter.
3. **"Technology development activities must be conducted within South Africa"**, except with TIA's
   written prior authorisation. The lab's development happens on an SA phone - this is satisfiable.
4. For foreign-owned IP, the IP must be **licensed or assigned to a local institution/entity**, and must
   meet **minimum SA equity ownership and B-BBEE requirements** per the B-BBEE Act.
5. TIA funds "SMMEs and industry" for the "development and commercialisation of innovation from
   growth companies" - i.e. a growth-company story, not a sole-practitioner consultancy.

**Consequence for the pivot question:** the binding constraints are *entity status, where the work is
done, who owns the IP, and B-BBEE equity* - **not the subject area.** The pasted criteria summary implies
the pivot needed is thematic. It is not. Digivasconnect already satisfies 1, 2 and 3.

### Where the pivot actually has to happen (the real gaps)
- **IP assignment.** Everything in the lab was built as an individual's tooling: the WhatsApp automation
  stack, the APK triage pipeline, the devscope/check_evidence gates, the AI memory layer. For a TIA
  application these must be **owned by Digivasconnect (Pty) Ltd**, with assignment documented. This is
  paperwork, and it is the single highest-leverage item on the list.
- **SARS tax compliance status**, not the outdated "Tax Clearance Certificate" wording.
- **B-BBEE affidavit** (EME) or verification.
- **One specific innovation claim.** Not "we build software" - a named product with a problem, a
  prototype, and a commercialisation path.

### The two product claims the lab can already stand behind
Both sit inside TIA's verified ICT focus areas (Digital Economy / Artificial Intelligence / Advanced
Communication Systems / Cyber infrastructure and security) *and* are sellable privately without any grant:

1. **SME WhatsApp automation** (the bridge + salesbot + feed stack, already built and supervised).
   Fits "Digital Economy" and "scalable inclusive ICT solutions". Sellable today at R1,200/build-job.
2. **Offline Android app security audit** (re_apk.sh + axml.py + the devscope/check_evidence gates).
   Fits "Cyber infrastructure and Cyber security". Sellable today as a priced audit, and it is exactly
   the analysis done on the MiniPay APK earlier in this session.

The branded streaming app (com.digivas.connect) is a real product but is **not** a TIA focus area - it
should stay a private-revenue asset, not the grant story.

### Honest sequencing
1. Fix the two live defects first (salesbot reported DOWN by the watchdog; replies still gated).
2. Do the paperwork: IP assignment, tax compliance, B-BBEE. Weeks of elapsed time, not weeks of work.
3. Run the private rail for cash while the paperwork matures - the advert is written and the catalog is loaded.
4. Only then take one of the two product claims into an open call, with the private-rail revenue as
   traction evidence. Grant assessors weight demonstrated traction heavily; a funded application with
   zero customers is the weakest version of this story.

**What a pivot should NOT do:** abandon the revenue-generating service work to chase grant subject
matter. The subject list is not the gate - entity status, SA-conducted development, IP ownership and
B-BBEE are, and three of those four are already satisfied or are pure paperwork.
