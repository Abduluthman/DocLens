# Measurement and visualisation

Use a horizontal bar chart for comparable bounded retrieval metrics, with a zero baseline and 0–1 scale. Label every series and exact value. Supply the same values in a semantic table. Never use a gauge that resembles answer confidence.

BM25 uses cobalt; MiniLM teal #007B70; Hybrid ochre #A55A00. These bar fills are graphical marks, not normal text colours. Text stays in semantic ink. Dark equivalents are #74D4C3 and #FFCD7D. In dark mode retain named labels and distinct background tracks; new chart types need a separate contrast/colour-vision review. No claim relies on series colour alone.

The kit reproduces `evaluation/reports/retrieval-v1-held-out.json`: recall@5 .875/1/1, MRR@5 .875/.775/.917 for BM25/MiniLM/Hybrid. Eight supported questions contribute to supported recall; two unsupported questions are separate. Labels were agent-reviewed, independent human review is pending, and the previously held-out set is now exposed. No generated-answer accuracy is measured here.

When results change, update the fixture from a named report with the freeze identity, sample denominator and metric definition. Never convert selected-label recall to a percentage of questions answered correctly. Keep source report links adjacent to the table.
