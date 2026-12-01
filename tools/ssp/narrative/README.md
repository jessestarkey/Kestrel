# Capability Narratives

Each file here is named for one SADD capability, such as `ID-4.md`, and holds that capability's narrative in the SSP. The narrative covers every in-scope outcome in the capability as one continuous story, without a break at each outcome. The SSP build adds a table beneath it, one row per outcome, with its status, controls, Security Implementation Plan record, and governing plan sections. A capability with no file shows a placeholder.

**Tense shows status.** Write planned work in the future tense, saying what KESTREL will do, from the Security Implementation Plan records. Once an outcome's work reaches Done on the board, rewrite its part of the narrative in the present tense, from what was actually delivered. Name the deployed products and where they run, say what is not yet done, and leave configuration values to the governing plan, which the table links.

Write plain prose a reader can follow without the SADD open, ordered so each paragraph leads into the next. Keep the house style: short direct sentences, no em dashes, no semicolons, and bare control IDs. Do not name outcomes in the prose, since the table carries that traceability.

The board sets each outcome's status. To record a deliberate gap tracked by a POA&M item, start the file with one line per affected outcome, then a blank line:

```
**Status:** ID-4.6: Does Not
```
