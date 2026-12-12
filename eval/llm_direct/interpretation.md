Written by hand from the 12 Dec run. If a later run changes the numbers above, update this text.

**The names are mostly fine; the evidence is not.** Every person the plain LLM named has an
OpenAlex profile under that name, and 87% have at least one of their 3 cited papers confirmed.
For "who works on this?" a plain LLM gives plausible, often relevant names. Its evidence is
weaker. About 3 in 10 of the papers it cites to justify a name are wrong as given: 6% are real
papers by other people, and 23% have no record in OpenAlex or Crossref. By the hand check, that
23% is mostly garbled versions of the person's real work and outright inventions, with very few
real papers the databases missed. Only half of the named people (49% on test papers) have all 3
papers right, and nothing in the answer shows which half. Even when told to name only real
papers, the model mixes real and invented citations in the same confident format.

**It does not find the real experts better than the pipeline.** On the 50 test papers, the
plain LLM recovers 6% of the real authors in its 5 names (Recall@5 by name). The pipeline
recovers 8% and the semantic-search baseline 10%. The LLM's Hit@5 (18%) is higher than the
pipeline's (12%), but part of that is memory. In a separate probe, the LLM could say who wrote 4
of the test papers, and all 4 are among its 9 hits. Without those 4, Recall@5 is 4% for the LLM,
6% for the pipeline and 10% for the semantic baseline (Hit@5: 11% and 9%). With 50 papers, the LLM-vs-pipeline gap is within
noise (paired: 5 papers better, 40 the same, 5 worse). So the honest claim is "no better", not
"much worse".

**For the judges' question ("why not just ask ChatGPT?").** Recall is about the same; the
difference is evidence. A plain LLM returns names with citations that a user must check one by
one, and about 3 in 10 fail. Every paper Scholar finder shows beside a name is taken from that
person's own OpenAlex works list, so it is a real record under their profile: retrieved, not
recalled. The failure left is OpenAlex filing a paper under the wrong profile (merged or mixed-up people), and the papers
shown beside each name are how a user catches that. The pipeline also shows which aspect each
person covers. It cannot remember the answer, because it searches only work published before
the paper's year.
