# 0003: Keep answer generation local initially

Status: Accepted direction; model and runtime selection pending.

## Context and decision

The project owner requested local generation for the next implementation phase. Plan for a locally executed generative model instead of a hosted generation API for the initial application.

The existing all-MiniLM-L6-v2 model creates retrieval embeddings and cannot serve as the answer generator. Select a separate generative model and runtime after checking available hardware, resource requirements, and response quality. This step does not install or configure that model.

Keep the generation client behind an explicit interface so model/runtime choices do not become embedded in Flask routes. Local inference avoids per-call hosted API billing but still consumes local memory, disk, and compute.
