# Postfiatd LoanBrokerDelete evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] Worked debt-rounding and
owner-count numbers use synthetic inputs, labelled where
they appear.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanBrokerDelete.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttLOAN_BROKER_DELETE` is transaction type 75,
delegatable, gated on `featureLendingProtocol`, with
privileges `mustDeleteAcct | mayAuthorizeMPT` and the
single required field `sfLoanBrokerID`
(`include/xrpl/protocol/detail/transactions.macro:972-977`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares only
`checkExtraFeatures`, `preflight`, `preclaim`, and
`doApply` (`LoanBrokerDelete.h:8-28`).
[FAKTA] `checkExtraFeatures` delegates to
`checkLendingProtocolDependencies`
(`LoanBrokerDelete.cpp:9-13`), so lending-protocol
dependency amendments gate the transaction in addition to
the macro feature.
[FAKTA] There is no `getFlagsMask` override
(`LoanBrokerDelete.h:8-28`), so the base class mask
applies: it returns `tfUniversalMask`
(`Transactor.cpp:303-306`), where `tfUniversal` is
`tfFullyCanonicalSig | tfInnerBatchTxn` and the mask is
its complement (`include/xrpl/protocol/TxFlags.h:62-63`).
[ANALISIS] Any specific (non-universal) flag bit is
therefore invalid for this transaction. The broker object
is `ltLOAN_BROKER` 0x0088, carrying `sfOwnerNode`,
`sfVaultNode`, `sfVaultID`, `sfAccount`, `sfOwner`,
`sfOwnerCount`, `sfDebtTotal`, and `sfCoverAvailable`
among its fields
(`include/xrpl/protocol/detail/ledger_entries.macro:535-553`).

## A2. Preflight

[FAKTA] Preflight has a single check: a zero
`sfLoanBrokerID` returns `temINVALID`
(`LoanBrokerDelete.cpp:18-19`); otherwise it returns
`tesSUCCESS` (`LoanBrokerDelete.cpp:21`). [ANALISIS]
Preflight does not check that the broker exists, who owns
it, or whether it still has obligations; those are
preclaim concerns (A3, A4). There is no amount field and
no fee-scaling override in the class
(`LoanBrokerDelete.h:8-28`;
`transactions.macro:972-977`).

## A3. Preclaim: existence, owner, obligations, vault

[FAKTA] Preclaim checks, in source order: a missing
broker returns `tecNO_ENTRY` (140)
(`LoanBrokerDelete.cpp:32-37`;
`include/xrpl/protocol/TER.h:306`); a sender who is not
the broker `sfOwner` returns `tecNO_PERMISSION` (139)
(`LoanBrokerDelete.cpp:39-45`; `TER.h:305`); a broker
`sfOwnerCount` other than zero — loans or other objects
still owned — returns `tecHAS_OBLIGATIONS` (151)
(`LoanBrokerDelete.cpp:46-50`; `TER.h:317`); a missing
vault for the broker `sfVaultID`, commented as a fatal
ledger inconsistency and coverage-excluded, returns
`tefBAD_LEDGER` (`LoanBrokerDelete.cpp:52-59`).
[ANALISIS] The order matters: a non-owner is rejected
before obligations are examined, and obligations are
rejected before the vault is even read.

## A4. Preclaim: residual debt and cover freeze

[FAKTA] If `sfDebtTotal` is non-zero it is rounded to
the vault asset scale with `roundToAsset` towards zero;
only if the rounded value is still non-zero does
preclaim return `tecHAS_OBLIGATIONS`, in a
coverage-excluded defensive branch whose comment says
remaining debt should have been wiped out by the last
loan deletion (`LoanBrokerDelete.cpp:63-81`).
[ESTIMASI] Synthetic examples at scale 2: debt 1.239
rounds to 1.23 and blocks deletion; debt 0.009 and
-0.001 round to zero and pass; debt exactly 0.01 blocks.
[FAKTA] Then, only when `sfCoverAvailable` is positive —
because that cover will be paid to the owner on
deletion — a deep-frozen owner check runs and its result
passes through unchanged
(`LoanBrokerDelete.cpp:83-94`). Zero or negative cover
skips the freeze check entirely as written
(`LoanBrokerDelete.cpp:87`). Success returns
`tesSUCCESS` (`LoanBrokerDelete.cpp:96`).

## A5. Apply: directory removal and cover return

[FAKTA] `doApply` re-peeks the broker and reads its
vault; either missing returns `tefBAD_LEDGER` as a
coverage-excluded impossibility
(`LoanBrokerDelete.cpp:107-113`). It captures the vault
pseudo-account, vault asset, and broker pseudo-account
(`LoanBrokerDelete.cpp:114-117`).
[FAKTA] The broker is removed from the owner's directory
first and from the vault pseudo-account's directory
second; either `dirRemove` failure returns
`tefBAD_LEDGER` (`LoanBrokerDelete.cpp:119-134`).
[FAKTA] The full `sfCoverAvailable`, as an amount of the
vault asset, is then sent from the broker pseudo-account
to the owner with the transfer fee waived; the send
result passes through unchanged on failure
(`LoanBrokerDelete.cpp:136-147`). [ANALISIS] The send is
attempted unconditionally, including when cover is zero;
there is no partial-cover or split-payee path.
[FAKTA] The broker pseudo-account's now-empty holding in
the vault asset is removed next, its result also passing
through unchanged (`LoanBrokerDelete.cpp:149-150`).

## A6. Apply: pseudo-account cleanup, erasure, owner count

[FAKTA] The broker pseudo-account must then exist
(`LoanBrokerDelete.cpp:152-154`) and be completely
clean: a non-zero balance, a non-zero owner count, or a
remaining owner directory each return
`tecHAS_OBLIGATIONS`, all coverage-excluded, in that
order (`LoanBrokerDelete.cpp:158-174`).
[FAKTA] The pseudo-account is erased first and the
broker object second (`LoanBrokerDelete.cpp:176-178`).
Only after both erasures is the owner account peeked; a
missing owner returns `tefBAD_LEDGER`
(`LoanBrokerDelete.cpp:180-183`). The owner count is
then decreased by exactly two — one for the broker
object, one for the pseudo-account
(`LoanBrokerDelete.cpp:185-187`). [ESTIMASI] Synthetic
example: an owner count of 10 becomes 8; a count of 2
becomes 0.
[FAKTA] Finally `associateAsset` is called on the erased
broker with the vault asset and `tesSUCCESS` is returned
(`LoanBrokerDelete.cpp:190-192`).

## A7. Result codes and negative cases

[FAKTA] Malformed: `temINVALID` (zero LoanBrokerID),
`temINVALID_FLAG` (any specific flag bit), `temDISABLED`
(feature or lending dependencies off) (A1, A2).
Claimable: `tecNO_ENTRY`, `tecNO_PERMISSION`,
`tecHAS_OBLIGATIONS` (owner count, residual rounded
debt), deep-freeze passthrough (A3, A4). Apply:
`tefBAD_LEDGER` impossibilities, cover-send and
holding-removal passthroughs, pseudo-account
`tecHAS_OBLIGATIONS` guards (A5, A6).
[ANALISIS] Negative space: LoanBrokerDelete never checks
cover against any minimum, never requires the cover to
be zero before deletion (positive cover is returned, not
forfeited), never touches vault assets-available/total
accounting, and never deletes or settles individual
loans — a non-zero broker owner count blocks it instead.

## A8. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a
  ledger, or prove `checkDeepFrozen`, `accountSend`,
  `removeEmptyHolding`, `dirRemove`, or
  `adjustOwnerCount` internals.
- Debt-rounding and owner-count examples are synthetic
  inputs exercising the cited formulas, not observed
  values; the real asset scale comes from the vault.
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
