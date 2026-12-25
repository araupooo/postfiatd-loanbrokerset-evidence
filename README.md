# Postfiatd LoanBrokerSet evidence pack

LoanBrokerSet transactor rules at a pinned commit:
transaction format (type 74, delegatable, sfVaultID
required) and lending-protocol dependency gate, no
specific flags (universal mask only) and no base-fee
scaling, preflight data-length and numeric-range caps,
modify-mode fixed-field ban, zero-ID and cover-rate-pair
checks, preclaim vault/broker ownership, vault-change
ban, debt-maximum floor at current debt total, create-only
holding and vault-freeze checks, debt-maximum precision
check, apply modify writing only data and debt maximum,
apply create directory links, two-step owner-count
reserve, pseudo-account and empty holding, field
initialization with loan sequence 1, and result codes.
Evidence: `evidence/2026-12-26-loanbrokerset/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
