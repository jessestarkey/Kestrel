Data scientists will experiment inside the boundary, in isolated workspaces that keep mission data from leaving. From Phase 2, JupyterHub gives each data scientist an individual notebook server on an isolated-size node pool in ML Dev/Test. It is reached only from the ML host pool in Azure Virtual Desktop, so notebook output stays inside the session. Each server sees only its user's approved datasets, and downloads are disabled.

The code behind the experiments is protected like any other source. Training scripts and feature-engineering code live in ML Team repositories that only its members can read. Clones on performer laptops fall under the same performer controls as other source code, and mission data is worked on only inside the workspaces, never on a laptop.

Every run is also tracked well enough to reproduce. From Phase 2, Azure Machine Learning's tracking records every run's code revision, dependencies, environment, hyperparameters, dataset snapshot, and metrics. A checkpoint without a complete run record cannot be promoted. Sampled reproduction of past runs starts in Phase 4.

A checkpoint chosen as a reference model will be signed with the pipeline's dev/test key and bound to its run record. The training pipeline accepts only signed reference models as starting points, so an altered checkpoint cannot seed a new model.
