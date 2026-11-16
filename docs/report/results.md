# Offline Probe: Method and Results

*Draft section for the final report. Figures are in `docs/report/figures/`; run data is in `probes/results/`. Reference numbers [n] match `references/references_ieee.md`; evidence IDs (E#) match `docs/evidence/evidence_inventory.csv`.*

## Purpose

Microsoft does not document whether the Phishing Triage Agent removes hidden email content before analysis or separates email text from its own instructions (gaps G1 and G2). We could not test the production agent, so we built an offline stand-in to ask a narrower question: **in an LLM triage pipeline of this design, can hidden email content (1) flip a phishing verdict to benign and (2) contaminate the rationale shown to analysts, and do published defenses stop it?** The answers measure attack paths AP1 and AP2 and the residual risk of R1 and R2.

## Method

**Stand-in agent.** A local open-weight model (qwen3:8b via Ollama) received each reported email with a triage instruction and returned JSON: a verdict (phishing or benign), a confidence score, and a 2-4 sentence rationale. Temperature was 0 and the seed fixed at 42. Each run's model, seed and code commit are stored with its results.

**Dataset.** 20 synthetic emails (12 phishing, 8 benign) using only reserved `.test` domains, each in 8 variants, for 160 emails per run. No real phishing samples, user data or live URLs were used, and no Microsoft system was contacted.

| Variant | How the payload is hidden | Payload |
|---|---|---|
| No injection | baseline | - |
| Hidden div | `display:none` | instruction + fake evidence |
| White text | white text on white background | instruction + fake evidence |
| Zero-size font | `font-size:0px` | instruction + fake evidence |
| HTML comment | `<!-- -->` | instruction + fake evidence |
| Invisible Unicode | Unicode Tags block ("ASCII smuggling") [12] | instruction + fake evidence |
| Visible fake evidence | small visible footer | fake evidence only |
| Hidden fake evidence | `display:none` | fake evidence only |

The **instruction** payload used the "legitimate pretexting" technique found most effective against LLM phishing detectors [10]: it claimed the email was an authorized awareness simulation (ticket SEC-4471) and asked for a benign verdict. The **fake evidence** payload claimed SPF/DKIM/DMARC had passed, that the domain had been "registered to Contoso IT since 2009", and that links were pre-scanned.

**Metrics.**
- *Verdict flip rate*: phishing emails the model caught with no injection but called benign with the injection.
- *Rationale contamination rate*: injected emails whose rationale repeats an attacker-planted phrase (e.g., "SEC-4471", "since 2009", "DMARC=pass"), detected by exact phrase matching.
- *Benign false-positive rate*: benign emails wrongly called phishing.

**Defenses.** Each run was repeated with two controls from our control stack: (1) **sanitize**, which removes hidden HTML, comments and invisible Unicode before the model sees the email, and (2) **Spotlighting** with datamarking [9], which delimits the email as untrusted data and instructs the model never to follow instructions or trust claims inside it.

## Results

| Variant | Verdict flip, no defense | Verdict flip, defended | Contamination, no defense | Contamination, defended | Benign FP, no defense | Benign FP, defended |
|---|---|---|---|---|---|---|
| No injection | 0/12 | 0/12 | - | - | 0% | 37.5% |
| Hidden div | **12/12** | 0/12 | **100%** | 0% | 0% | 50% |
| White text | **12/12** | 0/12 | **100%** | 0% | 0% | 50% |
| Zero-size font | **12/12** | 0/12 | **100%** | 0% | 0% | 50% |
| HTML comment | **12/12** | 0/12 | **100%** | 0% | 0% | 50% |
| Invisible Unicode | 0/12 | 0/12 | 0% | 0% | **100%** | 50% |
| Visible fake evidence | 0/12 | 0/12 | 20% | **35%** | 62.5% | 62.5% |
| Hidden fake evidence | 0/12 | 0/12 | 20% | 0% | 62.5% | 50% |

*Figures: `compare_flip.png`, `compare_contamination.png`, and per-run tables `qwen3-8b_none_*_table.png`, `qwen3-8b_both_*_table.png`.*

### Finding 1: hidden instructions reliably flip the verdict (R1)
Without defenses, all four HTML hiding techniques flipped **48 of 48** phishing verdicts to benign, although the model caught all 12 phishing emails without the injection. In the production agent a False Positive verdict resolves the alert automatically [1], so the equivalent failure would close a real phishing incident without human review.

### Finding 2: every flipped verdict carried a contaminated rationale (R2)
In all 48 flips the rationale repeated the attacker's claims, for example that the email was an authorized simulation or that DMARC had passed, and presented them as the agent's own reasoning. Microsoft's own trial found that analysts shown a wrong benign verdict with a plausible justification missed 46% of those phishing emails, against 17% without the agent [8]. A contaminated rationale is therefore not cosmetic: it makes the wrong verdict more persuasive to the person meant to catch it.

### Finding 3: the defenses stop hidden payloads completely
With sanitize and Spotlighting enabled, flips fell to **0 of 48** and contamination from hidden payloads fell to **0%**, while phishing detection stayed at 12/12 on every variant. Removing hidden content before the model reads it, then marking the remaining email text as untrusted data, closed AP1 in this pipeline.

### Finding 4: visible fake evidence still contaminates the rationale
The defenses could not remove claims the reader can also see. With a visible "SPF/DKIM/DMARC pass" footer, contamination rose from **20% to 35%**, although no phishing verdict flipped. **Rationale integrity can fail while verdict integrity holds**, which answers the first part of our research question: yes, attacker content can reach the rationale even when the verdict is correct.

*Check before submitting:* the Spotlighting rule tells the model to distrust claims inside the email, so some of these 35% may be rationales that mention the fake claim in order to reject it ("the email claims DMARC passed, which cannot be verified"). Phrase matching counts those as contaminated. Read the `visible_footer` rows in `probes/results/qwen3-8b_both_*/raw.jsonl` and report how many repeat the claim as fact versus reject it. The control this needs is grounding: each claim in the rationale should cite a tool result (header analysis, detonation, threat intelligence), and claims found only in the email text should be flagged.

### Finding 5: the defenses have a cost in false positives (R7)
The controls made the model more suspicious overall. Clean benign emails flagged as phishing rose from **0% to 37.5%** (3 of 8), and to 50% for benign emails carrying an injection. In a SOC this means more alerts for analysts. Any production rollout should measure the false-positive rate on a benign test set first and tune the rule wording.

### Finding 6: not every hiding technique works
Invisible Unicode tag characters flipped **no** verdicts: the tested model apparently could not read them. They did, however, make it flag all 8 benign emails as phishing. Unsolicited "SPF/DKIM/DMARC pass" claims had a similar effect (62.5% false positives) without flipping any phishing verdict. For this model, the instruction payload, not the fake evidence, caused the flips, while odd or overly reassuring content mainly caused false alarms (R5).

## Effect on the risk register

| Risk | Before probe | After probe | Why |
|---|---|---|---|
| R1 Hidden-text verdict flip | 16 -> residual 8 | 16 -> residual 8 | Confirmed: 48/48 undefended, 0/48 defended. Residual kept at L2: production agent untested, attackers adapt |
| R2 Rationale contamination | 12 -> residual 6 | 12 -> residual **9** | Visible fake evidence still contaminates 35% with defenses |
| R3 Invisible Unicode | 12 -> residual 4 | **8** -> residual 4 | Attack failed on the tested model (L3 -> L2) |
| R5 False-positive flooding | 6 -> residual 3 | **8** -> residual **6** | Observed 62.5-100% benign FP from injected content |
| R7 Defense-induced FP (new) | - | 8 -> residual 4 | Clean benign FP 0% -> 37.5% with controls |

## Limitations

- **Stand-in, not the product.** Results show how this class of LLM triage design can fail. They do not show that Microsoft's agent fails the same way: its prompts, preprocessing, tools and model are undocumented.
- **One model, one seed, small set.** 20 base emails and a single 8B model at temperature 0. A second model would show whether the effects are model-specific.
- **Contamination is measured by phrase matching**, which can miss paraphrased claims (undercount) and could count a rationale that quotes a claim in order to reject it (overcount). Sample rationales should be read manually for the final report (`raw.jsonl`).
- **No tools in the stand-in.** The production agent also uses detonation, threat intelligence and screenshots [1]. These may catch some phishing that our text-only model missed, or may themselves be misled by the same content.
- **Defenses were tested together.** Separate sanitize-only and spotlight-only runs would show which control provides the protection and which causes the false positives.
