# Postfiatd LoanBrokerDelete evidence pack

LoanBrokerDelete transactor rules at a pinned commit:
transaction format (type 75, delegatable, LoanBrokerID
required) and lending-protocol dependency gate, no
specific flags (universal mask only), preflight zero-ID
check, preclaim existence, owner, owner-count
obligations, vault, residual-debt rounding towards zero
at vault scale, and positive-cover deep-freeze checks,
apply directory removal from owner and vault
pseudo-account, cover return to the owner with transfer
fee waived, empty-holding removal, pseudo-account
cleanliness guards, erasure of pseudo-account and broker,
owner count decreased by two, and result codes.
Evidence: `evidence/2026-12-26-loanbrokerdelete/`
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
