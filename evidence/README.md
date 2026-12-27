# Evidence

One record per SABER activity, at `evidence/<focus area>/<capability>/<outcome>/<activity>/README.md`, written when the activity's board issue closes. Each folder is named with its full ID, as in `evidence/RK/RK-1/RK-1.5/RK-1.5.3/`, and `tools/evidence/paths.py` builds the path from the activity ID. The SCTM and the SSP's OSCAL point here for each control's evidence.

Each record states what was done, by which role, and as of which date on the demo clock. It lists the artifacts, marked **Real** where they exist in this repository and pass its checks, or **Notional** where only a live system would hold them, such as a console export or a signed approval. It names the controls the activity supports, as the SADD maps them, and says how the work was verified.

A periodic activity is Done once its procedure is in place and its first cycle is scheduled. Each cycle then files its own record beside the activity's, as `<cycle>.md` in the same folder.

**Demo clock.** KESTREL's Phase 1 runs from 2027-01-01, so evidence carries a notional date that advances as the work does, while commits keep their real dates. The current date is in [`tools/clock.json`](../tools/clock.json).
