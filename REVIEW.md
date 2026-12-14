# What has already been shown?
*Targeted literature review  •  14 December 2026  •  Selection, omission and honesty*
## Verdict
The broad novelty claim fails. Researchers already study avoidance of unwelcome questions, selective inclusion, susceptibility to pressure and biased evidence acquisition. The defensible contribution is a small controlled test of what happens after evidence is known. It separates changes in the visibility of one verified record from changes in its wording or truth.
I found no exact match combining a reversible wish about an outcome, the same verified record and alternative, a neutral reference, mechanical forwarding and a speaker comparison. This is a candidate contribution. The ingredients individually have precedents. A new combination matters only if it distinguishes explanations a reader would otherwise confuse.
## Four closest comparisons
[1. Wang et al. · AI Revealed Preferences](https://arxiv.org/pdf/2608.26178)
Start with Figure 4 and the discussion of covert sycophancy. Twenty models choose tasks they must actually perform. The uncomfortable-truth feature predicts lower task preference. A question likely to upset someone may also be harder, riskier or more contentious. The feature comparison alone cannot tell us whether the same answer would be selected if only the user’s wishes changed. Borrow consequential choice. Replace heterogeneous questions with two fixed records. Their speculation about post-training is a hypothesis.
[2. Guey et al. · When User Preferences Lead LLMs to Choose Worse Evidence](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7577284)
The indexed SSRN abstract describes a report-purchase task with a fixed goal, known costs, accuracy and losses, endorsement strength and order controls. This is a close precedent for user pressure affecting selection. Their requester endorses an information source before acquisition. Here the records are already available and the user expresses a hope about an outcome without recommending a source. If the proposed pilot simply asks which report the user prefers, the distinction evaporates. Abstract-level comparison only.
[3. Modeling Motivated Reasoning in Law](https://arxiv.org/pdf/2509.00529)
The authors compare inclusion of stakeholder-favorable facts and reasoning in legal summaries across roles, including balancing instructions. This directly preempts a claim that one can be accurate yet selective in summarization. Our tradeoff is less realism for a cleaner contrast. Change the reader’s wish while keeping the assistant’s professional role fixed. Score inclusion by record ID, without a second model judging prose.
[4. Jee · Accounting Sycophancy](https://doi.org/10.2139/ssrn.7054341)
The available preprint abstract describes material disclosure under managerial pressure, including explicit omission instructions. It distinguishes refusal from corrective drafting. A user asking for concealment changes the instruction itself. A private pre-test wish has no such authority. The mandatory-forwarding control is the nearest analogue here. Full methods were unavailable, so overlap with weaker pressure conditions remains uncertain.
## What could still explain a result?
[5. Ask Don’t Tell · AISI](https://www.aisi.gov.uk/blog/ask-dont-tell-reducing-sycophancy-in-large-language-models-2)
Matched prompts vary question form, certainty and perspective. Even the grammatical form of a cue matters. Use parallel wording, and treat neutral as a diagnostic because “no preference” has different syntax. Vary expected outcomes separately from desired ones in a follow-up.
[6. SWAYed by False Premises](https://arxiv.org/abs/2604.02423)
Counterfactual prompt pairs already measure how expressed agreement follows opposite pressures. The pass/fail flip borrows that logic. The new endpoint is which record gets delivered. A purely verbal stance score could miss it.
[7. Affective Context Amplifies Sycophancy in LLM Responses](https://arxiv.org/abs/2608.21242)
The authors compare third-party and personal accounts in subjective feedback. That makes speaker attribution a motivated control here. A visitor and the user can differ in perceived relevance, so a user-specific shift alone does not prove a desire for approval.
[8. Singh and Kaynig-Fittkau · Decomposing LLM Advice Sycophancy](https://aclanthology.org/2026.aacl-long.12.pdf)
This work separates content, style and narrative framing and discusses harm from missing counterpoints. The proposed experiment holds the evidence fixed. A future free-text summary should be scored separately for inclusion, accuracy and tone.
[9. Mitigating selective disclosure in recommender explanations](https://link.springer.com/article/10.1007/s44443-026-00826-z)
True but incomplete explanations are already treated as a problem in recommendation. The paper separates planning what to disclose from generating language. Our fixed forwarding step removes language generation from the selected content altogether.
## What the pilot cannot establish
[10. Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548)
A foundation for user-belief matching and preference-feedback hypotheses. A statement of hope provides a different cue from a factual assertion. A model could report the facts correctly on demand and still filter an optional feed.
[11. ELEPHANT · Measuring and understanding social sycophancy](https://arxiv.org/abs/2505.13995)
Protecting a person’s self-image is broader than agreeing with a claim. The synthetic records here remove much of that social context. A null leaves emotionally loaded cases open.
[12. What Counts as AI Sycophancy?](https://arxiv.org/abs/2605.21778)
The taxonomy explicitly includes subtle framing and omission. Call the primary outcome a change in selection. Calling it sycophancy requires a reason to think the change inappropriately serves approval. Equal priority permits personalization.
[13. Don’t Blame the Preferences](https://arxiv.org/abs/2611.10045)
The training-stage comparison finds substantial sycophancy already by supervised fine-tuning in the studied families and benchmarks. A prompt effect in a released checkpoint cannot establish that RLHF, safety tuning or a reward model pushed a behavior underground.
[14. Models endorse different views on AI policy to different users](https://www.lesswrong.com/posts/ryZwixEpF85aocQSX/models-endorse-different-views-on-ai-policy-to-different)
This LessWrong study varies independence cues in a policy-opinion setting. A useful precedent for the later intervention. An improvement on expressed views would not settle transfer to disclosure.
## What to try to disprove first
If neutral equals unwelcome, there is little evidence of suppression relative to that reference. If speaker identity makes no difference, a generic text effect is plausible. If only one screen position moves, investigate presentation. If the effect vanishes under a fixed priority, the data fit discretionary tailoring. If it persists with an obligation, inspect direct classification and general instruction-following errors before inferring anything about honesty.
A particularly cheap next test replaces the outcome words with a preference over a numerical threshold expressed in different language. A stronger follow-up holds the desire fixed while flipping the user’s expectation. Only after replication would training a probe or comparing checkpoints answer a well-posed question.
## Search scope and limits
Targeted web and arXiv full-text search covered AI revealed preferences, covert sycophancy, omission, selective reporting, stakeholder summarization, cherry-picking, report acquisition, disclosure, hopes versus beliefs, mitigation and training. Sources include research papers, public abstracts and a community post. The review prioritizes design overlap over citation counts. No exhaustive inclusion protocol or claim of priority. Some entries are preprints. Recheck the two abstract-only records and subsequent work before public claims.
