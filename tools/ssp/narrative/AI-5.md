Before a model can be certified, it will be tested against the attacks its threat model names. Testing starts in Phase 3, when the first models approach certification, and the PMO ISSE sets the corpora and the thresholds as the AI Cyber T&E director.

Language model use cases face two kinds of attack. The first is jailbreaking. The mission teams test every language model use case against a versioned jailbreak corpus before Certification to Field, and fix what it finds. The corpus includes attempts specific to KESTREL, such as asking for sources and methods.

The second is prompt injection. PyRIT and garak test every path content takes into a language model use case, and the owning mission team fixes what they find. For the analyst assistant, that includes reports and IL6 releases. For the mission-planning agent, it includes injected tool responses.

Each fixed finding of either kind joins a promptfoo suite that reruns on every model, system prompt, or guardrail change, with promptfoo's remote generation and telemetry turned off.

Detection models are tested differently. The ML Team tests each one against evasion within its robustness budget, using the Adversarial Robustness Toolbox. Tests include adversarial patches and camouflage for imagery, and spoofed emitters for signals, and results are measured against the AISP's thresholds.

Poisoning tests seed a controlled fraction of a data snapshot with triggers and flipped labels, and replay federated rounds with crafted updates. The real pipeline then trains in the evaluation environment, and the test measures what the data screens and the aggregator catch. Each detection model is also tested on inputs unlike its training data, such as new weather, terrain, sensor faults, and emitters. That test checks that the model lowers its confidence rather than giving a wrong answer with high confidence.

Privacy attacks get their own tests. Membership inference and model inversion tests run against each model trained on imagery that includes people, and against any model fine-tuned on reports. They show whether a specific training record can be recovered from the model.

Beyond the teams' own testing, the penetration testing contract includes an AI red team, independent of the performer and scoped by the PMO ISSE. It attacks each new use case and each foundation model change in combination, rather than one model at a time. One example is a planted report that steers the analyst assistant into misusing an agent's tool.

The results are published. The pipeline generates a model card for each certified version from its validation results, published in Confluence. The card states the model's intended use, tested limits, known failure modes, and retraining envelope.

Nevertheless, each test measures resistance only to the attacks its corpus contains. A technique published after certification is not covered until the corpora are updated. The quarterly re-tests of every fielded model, and the monthly re-test of the mission-planning agent, are what bring new techniques in.
