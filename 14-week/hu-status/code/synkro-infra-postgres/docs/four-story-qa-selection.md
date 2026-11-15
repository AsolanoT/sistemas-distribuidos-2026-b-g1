# Four-story QA selection

This delivery re-applies reviewed develop commits through QA child branches with `cherry-pick -x`. Sales is integrated before the Host. Infrastructure records the exact owner commits after those candidates are frozen. The four changed owner trees equal their reviewed develop trees; commit identities differ.

The QA selection records four immutable QA owner candidates; this main review variant selects the equivalent release candidates described below. Other compatible owner pins, including the exact Sales DB release required by Mongo recovery, remain unchanged. Historical INF-02 evidence and its lock fixture remain immutable.

A real isolated Compose verification of this selection is recorded separately from unit checks, previously executed develop checks, hosted CI and permanent-branch merges. A successful local run does not establish provisioned staging or production. Review, contract checks and required main approval keep their actual states. Main promotion must select the validated QA content through release children and its own cherry-pick provenance.

## Main review proposal

This release child re-applies the QA commits with a second cherry-pick provenance trailer. Its target-specific active lock selects the four release candidate commits whose application trees equal the QA-tested trees. Other owner pins, including the exact Sales DB release identity, remain unchanged. This is a proposal: final Infrastructure QA review and main peer/CODEOWNERS approval are still pending. The QA full execution belongs to its recorded QA root/lock; this main proposal is verified for content equivalence and is not relabelled as a new full main execution.
