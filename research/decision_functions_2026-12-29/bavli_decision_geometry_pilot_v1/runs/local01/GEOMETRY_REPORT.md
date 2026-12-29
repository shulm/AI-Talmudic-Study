# Retrieval on producer question views

Only 4 of 20 lexical queries and 3 of 20 E5 queries retrieved a useful analogue in the first three results under conservative grading. Neither method reliably retrieved compatible decisions here. The small difference cannot establish superiority. Input damage confounds both methods.

|Method and reader|Unrelated|Topic only|Analogue|Equivalent|Useful / 60|
|---|---:|---:|---:|---:|---:|
|TF–IDF A|40|14|5|1|6|
|TF–IDF B|43|12|5|0|5|
|TF–IDF minimum|43|12|5|0|5 (8.3%)|
|E5 A|41|15|3|1|4|
|E5 B|42|15|3|0|3|
|E5 minimum|43|14|3|0|3 (5.0%)|

Separate clean AI sessions judged the same 112 hash-ordered text pairs without representation, scores or rank. Exact agreement 103/112. Resolution used the lower grade on the nine differences, without a third semantic reading. Both methods reached broad relevance or better on 17/60. These are text-only judgments, without source confirmation or exhaustive recall. Even a shared legal rationale may depend on a missing condition. For example two accepted analogues concern liability for guarding damages, but the query lost its denial of responsibility. The grade concerns the displayed text.

## Index and controls

661 unique normalized views, one per strong component. Within each of nine tractates take up to 90 in seeded record-hash order, after excluding old components and their direct parallel neighbors. Query allocation 5 Bava Kamma, 5 Bava Metzia, 4 Shabbat, 3 Pesachim, 3 Berakhot by term filters. Scope is approximate. Query 2 involves non-sacrificial slaughter in the Temple courtyard, 587 concerns tefillin placement and 175 is too general. Keep all draws. No replacement or post-review tuning.

The exploratory normalization removed exact boundary matches to individual/unresolved aliases then stripped listed vowel marks, replaced other punctuation and non-alphanumerics with spaces and collapsed whitespace. No further Unicode composition. This failed the intended condition-preservation check. Across the 108 distinct displayed families, 9 lost the marker לא, 11 lost אם and 6 retained a narrow name-pattern hit. In the 20 queries the counts were 1, 3 and 2. These regex checks can miss prefixes or conflate senses. Query 22 reversed nonacceptance of guarding, 188 lost לאו and 110 still states two outcomes. Unmodified raw queries against the same processed index retained only 45/60 lexical and 27/60 dense neighbors. In the production mask audit, 1,892/2,264 question strings changed, 1,307 had adjacent Hebrew letters (including legitimate prefixes), and 39 had a Hebrew letter following a mask, a narrower possible word-break indicator. No automatic correction applied to sources.

TF–IDF used char_wb 3–5, sublinear TF, L2, 50,000 feature ceiling. Frozen MIT intfloat/multilingual-e5-small model and tokenizer at 614241f622f53c4eeff9890bdc4f31cfecc418b3 used CPU float32, literal query prefix followed by colon and space, masked mean and L2. See encoding.json for file hashes, versions, input hashes and lengths in processed, raw, probe order. Maximum 78 of 512 tokens. Zero truncations or zero index vectors. No pair reached SequenceMatcher ratio .85. Same tractate hits were 22/60 lexical and 14/60 dense, same producer family 25 and 22. Largest producer codex_fv2 had 22 hits each. Largest tractate share 12/60 each. This index was never predictive preprocessing.

## Three constructed pairs

These researcher-made diagnostics are neither quotations nor rulings. Cosine and shared top-three count follow.

|Change|Lexical|E5|
|---|---|---|
|Guardian negligent to not negligent|.979 / 3|.994 / 3|
|Moving an object on Shabbat in a yard to a street|.768 / 3|.969 / 2|
|Seller to buyer seeking reversal after payment|.793 / 1|.962 / 1|

The changes alter fault, domain and legal actor respectively. In particular both rankings retained the same three neighbors under negation. Proximity alone supplies no entailment test. Probe code in geometry.py records exact wording. The index and grades are exploratory and compromised by masking. No second search for better results.
