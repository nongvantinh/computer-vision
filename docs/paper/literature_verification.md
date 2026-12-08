# Literature verification for paper-final.tex

Date of check: 2026-12-08. Files `paper-final.tex` and `references.bib` were not modified. Proposed BibTeX is in `references_proposed.bib`.

Method: each entry was checked on an arXiv abstract page, a proceedings page, Crossref/OpenAlex records, or a publisher/search result for the primary record. OpenReview and dblp blocked automated fetches (bot checks), and JSTOR returned a client challenge. For ICLR papers the venue therefore comes from the arXiv listing, the official iclr.cc poster page (Madry, Guo) or search results quoting the official pages (Szegedy, Goodfellow). Where a detail rests only on a search result or on the arXiv comments field, the table says so.

## 1. Status of every existing entry

Legend: V = verified, C = corrected (see `references_proposed.bib`), U = unverifiable in part.

| Key | Status | Notes |
|---|---|---|
| madry2018pgd | V | Title, five authors, and "ICLR'18" confirmed on the arXiv listing; iclr.cc poster page 2018 confirms title, authors, venue. OpenReview itself was blocked. |
| athalye2018obfuscated | V | PMLR page: ICML 2018, vol. 80, pp. 274-283, three authors. BPDA claim matches the paper (the paper applies BPDA to bit-depth reduction and JPEG; see section 3). |
| tramer2020adaptive | V | NeurIPS 2020 page: title, four authors, vol. 33. Abstract: 13 defenses broken, attacks "cannot be automated", consistent with the paper's use. |
| carlini2019evaluating | V | arXiv 1902.06705: nine authors as listed, 2019, a living document (arXiv-only is the right type). |
| das2018shield | V | arXiv 1802.06816 and Crossref: eight authors, KDD 2018, pp. 196-204, DOI correct. Abstract matches the paper's description (JPEG, randomization, retraining on compressed images). |
| guo2018countering | V | arXiv 1711.00117: four authors, submitted to ICLR 2018; iclr.cc poster page 139 confirms ICLR 2018 poster. Reported setting is "strong gray-box" and black-box, not adaptive white-box. The paper only says the transformations "were proposed", which is accurate. See section 3 for the later break. |
| dziugaite2016study | V | arXiv 1608.00853, three authors, 2 Aug 2016. Abstract: JPG compression often reverses the accuracy drop for small FGSM perturbations, not for larger ones. |
| liu2024llava15 | V with note | Crossref (IEEE DOI) lists pp. 26286-26296; the CVF page checked earlier gave 26296-26306. The bib follows the CVF page. The two sources disagree and neither was re-opened today. Authors and venue (CVPR 2024) confirmed. |
| radford2021clip | V | PMLR page: 12 authors, vol. 139, pp. 8748-8763, ICML 2021. |
| deng2009imagenet | V | Crossref: CVPR 2009, pp. 248-255, six authors. |
| qi2024visualaaai | V | Crossref: AAAI vol. 38 no. 19, pp. 21527-21536, 2024, six authors. Note the claim attached to it in the Introduction ("small, bounded changes ... can steer its answer") is broader than the paper, which is about jailbreaking aligned models. Zhao et al., Schlarmann and Hein, and Bailey et al. (section 3) support answer steering directly. |
| szegedy2014intriguing | V (venue indirect) | arXiv 1312.6199 lists seven authors in the bib's order. ICLR 2014 (Banff) comes from the dblp-linked arXiv page and a search result quoting the proceedings entry. The arXiv record itself has no comments field. |
| goodfellow2015explaining | V (venue indirect) | arXiv 1412.6572: three authors; the PDF header reads "Published as a conference paper at ICLR 2015" (search result), and OpenAlex lists the ICLR source. |
| dettmers2023qlora | V | NeurIPS 2023 page: four authors, vol. 36. The abstract names the 4-bit NormalFloat data type (NF4 claim in the paper's Table is supported). |
| belkind2023openimagecdr | V | arXiv 2307.14057: Eli Belkind, Ran Dubin, Amit Dvir; 26 Jul 2023; arXiv only (no venue found). The paper's description (image CDR that alters pixels to disable hidden content) matches the abstract. |
| raber2025keepitreal | V | arXiv 2508.05489: four authors; comments say NeurIPS 2025 workshop (ReliableML). Bib note is right. |
| zhang2026tokencompression | C | arXiv 2601.21531 gives full names (Xinwei Zhang, Hangcheng Liu, Li Bai, Hao Wang, Qingqing Ye, Tianwei Zhang, Haibo Hu). The bib's initials are correct but incomplete. Comments: "Accepted by ICML 2026" (v2, 17 May 2026). Paper's description (compression inside the model, not preprocessing) matches the abstract. |
| dangerzone | V with note | Official site (dangerzone.rocks) and the freedomofpress/dangerzone repository: untrusted PDFs, office files or images are converted in a sandbox to pixels and rebuilt as a PDF; AGPL-3.0; current release 0.11.1. The paper used 0.11.0, as the bib note says. The repository text lists images as an input type, which supports using it as an image preprocessor. A repository entry is proposed as an addition. |
| safm49 | C | The README title is "SAF-M-49: Multimedia Content Sanitization", not "Multimedia Content Disarm and Reconstruction". The README describes the control as CDR, first published 2025-10-10 (so year 2025, not 2026), and credits Sumit Yadav in its version history. It lists mitigated techniques SAF-T1110 (multimodal prompt injection via images/audio), SAF-T1027, SAF-T1102, and rates effectiveness "High". The page as read contains no empirical evaluation and names SAF-M-50 (OCR scanning) as a complement. The paper's statement that published guidance "recommends" multimedia CDR against prompt injection is accurate; the paper should avoid implying the guidance is evidence of effectiveness. |
| newcombe1998 | V (add DOI) | Crossref: Stat. Med. 17(22):2635-2650, one author. DOI added. Crossref also holds a separate item for Stat. Med. 18(24):3511-3513 whose title refers to Newcombe's paper (probably a correction note); it was not opened, so check it if the Wilson-score formulas are quoted. |
| holm1979 | V (JSTOR page not opened) | OpenAlex: Sture Holm, Scandinavian Journal of Statistics, vol. 6, pp. 65-70, 1979. A search result for the JSTOR record gives issue 2 and stable ID 4615733. JSTOR blocked direct access. Treated as verified on two independent records; issue number rests on the search result. |
| clopper1934 | V | Crossref: Biometrika 26(4):404-413, 1934, DOI matches. |
| mcnemar1947 | V | Crossref: Psychometrika 12(2):153-157, 1947, DOI matches. |

Entries with remaining caveats: Szegedy and Goodfellow (venue from secondary pages), Holm (issue from search result), LLaVA (page range conflict between sources), Belkind (arXiv only).

## 2. Two 2026 papers named by an earlier reviewer

The reviewer's titles were not given in this task. `REVIEW_CHECKLIST.md` lists three candidates that were not cited. All three were found and checked:

- DiffCAP: Jia Fu, Yongtao Wu, Yihang Chen, Kunyu Peng, Xiao Zhang, Volkan Cevher, Sepideh Pashami, Anders Holst. TMLR 2026 (PDF header "Published in Transactions on Machine Learning Research (06/2026)"), arXiv 2506.03933 v2 of 10 Jun 2026. Author list is now verified.
- Directional-bias test-time defense: Liangsheng Liu, Si Chen, Jiamin Wu, Weiwei Feng, Zhixin Cheng, Xiaotian Yin, Wenfei Yang, Tianzhu Zhang. arXiv 2606.06186, comments "Accepted by ICLR2026". The target is CLIP-style models.
- F3 (2025, not 2026): Yudong Zhang, Ruobing Xie, Yiqing Huang, Jiansheng Chen, Xingwu Sun, Zhanhui Kang, Di Wang, Yu Wang. ACM Multimedia 2025 (BNI track), arXiv 2506.01064; DOI and pages from a search result.

If the reviewer meant other 2026 papers, they were not identified here.

## 3. Gap analysis by topic

Section names refer to `paper-final.tex` (Introduction; Related work with paragraphs "Adaptive attacks", "Input transformation defenses", "Related robustness studies", "Content Disarm and Reconstruction", "Research gap"; Discussion/Limitations).

### 3.1 Adaptive attacks and gradient obfuscation

Already cited: Athalye, Tramer, Carlini 2019. Additions:

- Croce et al. 2022 (ICML) tests adaptive test-time defenses and builds on the Carlini 2019 checklist. Cite in "Adaptive attacks" for guidance specific to defenses that adapt at inference.
- Athalye et al. should be cited more specifically. Its table of ICLR 2018 defenses lists Guo et al. (ImageNet, 0.005 l2) at 0%, and the text states that BPDA was used against bit-depth reduction and JPEG compression, with BPDA/EOT-style attacks against the other input transformations. This bears directly on the paper: the BPDA-through-JPEG idea has already been applied to JPEG in classifiers. The paper's own contribution is the VLM setting, a targeted output hijack, and a deployed CDR tool, and the Related work text should say that plainly instead of presenting BPDA as only a general method.

### 3.2 Input transformation and JPEG defenses and their breaks

Already cited: Guo, Das, Dziugaite. Additions:

- Shin and Song 2017 (NIPS 2017 MLSec workshop): attacks JPEG-based defenses by inserting a differentiable approximation of JPEG into the target model, up to 691 times the baseline success rate; they note that earlier JPEG defense papers did not consider adaptive adversaries. Cite in "Input transformation defenses". This pre-empts any suggestion that differentiable-approximation attacks on JPEG preprocessing are new.
- Reich et al. 2024 (WACV): a differentiable JPEG that models clipping, quantization tables and color conversion more closely than earlier approximations. Relevant for the choice of JPEG surrogate; cite where the paper describes its JPEG 50 gradient approximation.
- Xiao et al. 2019 and Quiring et al. 2020 (USENIX Security): image-scaling attacks exploit the resize step in preprocessing pipelines. Cite near the resize/re-encode motivation in the Introduction, since the paper treats preprocessing as a defense surface.
- Räber et al. 2025 is already cited; its finding that realistic reconstructions resist attack better is the closest result to the Dangerzone convergence discussion.

Prior-result flags:
- Guo et al. reported results under gray-box and black-box attackers; Athalye et al. later reduced accuracy to 0% under their adaptive attacks. The paper's sentence "A defense that works against an attacker who ignores it often fails once the attacker optimizes through it" is consistent with this and could cite both.
- Dziugaite et al. found compression helped for small FGSM perturbations but not for larger ones. This is consistent with an epsilon-dependent JPEG effect in the paper's results.

### 3.3 Adversarial robustness of vision-language models

Already cited: Qi et al. (AAAI 2024), Zhang et al. 2026. Additions (Introduction and "Adversarial examples and targeted attacks"):

- Carlini et al. 2023 ("Are aligned neural networks adversarially aligned?", arXiv): multimodal models accept image perturbations that induce arbitrary behavior, and weak attacks should not be read as robustness.
- Zhao et al. 2023 (NeurIPS 2023): targeted adversarial images crafted on CLIP/BLIP transfer to MiniGPT-4, LLaVA and others, and query access raises targeted success. Relevant because the paper screens on the CLIP encoder.
- Schlarmann and Hein 2023 (ICCV AROW workshop): imperceptible image changes steer captions of multimodal foundation models. Supports the Introduction claim currently attached to Qi.
- Bailey et al. 2023 ("Image Hijacks", arXiv): adversarial images controlling LLaVA with over 80% success for four attack types, including forcing attacker-specified output. This is the closest prior work to the paper's attack goal (benign targeted output hijack on LLaVA). Cite in Related work and state the difference: the paper evaluates defenses, not a new attack.
- Dong et al. 2023 (Bard technical report): transfer attacks on a commercial system, and attacks that evade two Bard defenses (face and toxicity detection). Relevant to the claim that deployed systems add preprocessing and filters.
- Schlarmann et al. 2024 (Robust CLIP, ICML 2024): adversarially fine-tuned CLIP encoder removes the attacks on LVLMs that use it. A model-side alternative to preprocessing defenses.
- Shayegani et al. 2023 (Jailbreak in pieces): embedding-space attacks needing only the vision encoder. Optional; supports encoder-only screening.

### 3.4 Multimodal and visual prompt injection

The paper's pixel-space PGD attack is not typographic, so these are context, for Related work and the SAF-M-49 sentence in the Introduction:

- Greshake et al. 2023: indirect prompt injection in LLM-integrated applications (text).
- Bagdasaryan et al. 2023: adversarial perturbations encoding an injected instruction in images and audio against LLaVA and PandaGPT. Closer to the paper's attack than typographic injection.
- Gong et al. 2025 (FigStep, AAAI): typography-based visual prompts jailbreak LVLMs, 82.50% average success over six models.
- Qraitem et al. 2024 and Azuma and Matsui 2023: typographic attacks and a defense for CLIP.
- Clusmann et al. 2025 (Nature Communications): visual prompt injection in medical VLMs.

Flag: re-encoding pixels does not remove text drawn in the image, since the rendered glyphs are the content. SAF-M-49 itself points to OCR scanning (SAF-M-50) as a complement, which is consistent with that. The paper's CDR results concern pixel perturbations only, and the Introduction should say CDR as a prompt-injection control is outside the evaluation.

### 3.5 Image purification and diffusion purification

Additions to "Related robustness studies":

- Samangouei et al. 2018 (Defense-GAN) and Nie et al. 2022 (DiffPure, ICML) as the generative-purification baselines. Defense-GAN was among the ICLR 2018 defenses attacked by Athalye et al. with BPDA.
- Lee and Kim 2023 (ICCV): shows standard white-box attacks may be suboptimal against diffusion purification and gives an evaluation guideline. Supports the paper's point that attack strength must be tuned.
- DiffCAP (Fu et al., TMLR 2026), F3 (Zhang et al., ACM MM 2025), and Liu et al. (ICLR 2026): purification or test-time defenses designed for VLMs and CLIP.

Flags that bear on the paper's claims:
- The paper's gap statement is scoped to "a deployed CDR tool" against an adaptive attacker on a VLM. DiffCAP and F3 evaluate purification on VLMs including LLaVA-family models (F3 reports BLIP-2, InstructBLIP and LLaVA-1.5; DiffCAP reports three VLMs), and both abstracts or repositories describe adaptive-attack tests (the F3 repository, as quoted in a search result, reports an adaptive-attack setting on LLaVA-1.5-7B; DiffCAP's adaptive BPDA/EOT results come from a secondary review and were not checked in the paper). The gap statement stays accurate only if the scope is kept, and the Related work should cite these as preprocessing-style defenses for VLMs that the paper does not compare against.
- Räber et al. and Lee and Kim both report that attack design strongly affects conclusions about purification, matching the paper's own convergence caveat.

### 3.6 Content Disarm and Reconstruction and document sanitization

- Belkind et al. 2023 (already cited) is the image-CDR reference; it reports evaluation on JPEGs with steganography and embedded malware, with image quality as a secondary metric. No security-against-adversarial-ML evaluation was seen in the abstract.
- Koch et al. 2024 (arXiv): polyglot file study with an image CDR tool, ImSan. Cite as a second image-CDR example in the CDR paragraph.
- A PDF CDR system (PdfCDR, Dubin, IEEE Access) appeared in search results only through ResearchGate and Academia. It was not verified on a primary page and is not included in the bib.
- No dedicated CDR survey paper was found. The privacy-oriented multimedia sanitization survey (arXiv 2207.02051) is about a different problem and is not proposed.
- Dangerzone has no paper. Cite the project site (already present) and the repository (new entry `dangerzonerepo`). Both describe the PDF-to-pixels-to-PDF flow and the AGPL-3.0 license. The tool is designed to protect the reader from malicious file content, which agrees with the paper's description.

### 3.7 Summary of items that contradict or pre-empt claims

1. Athalye et al. 2018 and Shin and Song 2017 already show BPDA or differentiable-surrogate attacks defeating JPEG preprocessing in classifiers. The paper should position its JPEG result as a VLM replication, not as new methodology.
2. Bailey et al. 2023 and Zhao et al. 2023 already show targeted output hijacking of LLaVA by perturbation. The paper's attack is a standard targeted PGD, and the novelty statement correctly covers only the defense evaluation.
3. DiffCAP, F3 and similar work evaluate preprocessing-type defenses on VLMs. "We found no evaluation" is acceptable only with the CDR-tool scope stated.
4. The Qi et al. citation in the first sentence of the Introduction supports jailbreak, not general answer steering.
5. SAF-M-49's title and year need correcting, and its effectiveness rating comes with no evaluation on the page.

## 4. Not found or not used

- A Dangerzone paper: none exists in what was searched.
- Primary page for Holm on JSTOR: blocked.
- OpenReview and dblp records: blocked by bot protection.
- Carlini et al. 2023 NeurIPS venue: not shown on the arXiv listing, so it is cited as a preprint.
- Bailey et al. venue: the arXiv listing names none; cited as a preprint.
- PdfCDR: only on aggregator sites, excluded.
