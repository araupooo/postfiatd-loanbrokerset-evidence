# Postfiatd LoanBrokerSet evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] Worked boundary numbers use
synthetic inputs, labelled where they appear.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanBrokerSet.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttLOAN_BROKER_SET` is transaction type 74,
delegatable, gated on `featureLendingProtocol`, with
privileges `createPseudoAcct | mayAuthorizeMPT`, required
field `sfVaultID`, and optional fields `sfLoanBrokerID`,
`sfData`, `sfManagementFeeRate`, `sfDebtMaximum`,
`sfCoverRateMinimum`, and `sfCoverRateLiquidation`
(`include/xrpl/protocol/detail/transactions.macro:955-966`).
The macro comment states it creates and updates a loan
broker. The class derives from `Transactor`, uses a
`Normal` consequences factory, and declares
`checkExtraFeatures`, `preflight`, `getValueFields`,
`preclaim`, and `doApply` (`LoanBrokerSet.h:8-31`).
[FAKTA] `checkExtraFeatures` delegates to
`checkLendingProtocolDependencies`
(`LoanBrokerSet.cpp:9-13`), so lending-protocol
dependency amendments gate the transaction in addition to
the macro feature.
[FAKTA] There is no `getFlagsMask` override and no
`calculateBaseFee` override in the class
(`LoanBrokerSet.h:8-31`); the base class therefore
supplies `tfUniversalMask` (`Transactor.h:297-299`),
where `tfUniversal` is `tfFullyCanonicalSig |
tfInnerBatchTxn` and the mask is its complement
(`include/xrpl/protocol/TxFlags.h:62-63`). Any specific
(non-universal) flag bit is therefore invalid, and the
base fee is the normal transactor cost with no
LoanBrokerSet-specific scaling. The broker object is
`ltLOAN_BROKER` 0x0088 with required sequence, owner/vault
nodes, vault ID, pseudo-account, owner, and loan sequence,
and defaulted data, fee/cover rates, debt total/maximum,
and cover available
(`include/xrpl/protocol/detail/ledger_entries.macro:535-552`).
[ANALISIS] Presence of `sfLoanBrokerID` is the
create-versus-modify switch throughout preflight,
preclaim, and apply (A2, A4, A5): absent creates a new
broker for the vault, present modifies that broker.

## A2. Preflight

[FAKTA] Preflight runs in source order, all failures
`temINVALID`: non-empty `sfData` longer than
`maxDataPayloadLength` = 256
(`LoanBrokerSet.cpp:21-23`; `Protocol.h:261`);
`sfManagementFeeRate` outside 0..`maxManagementFeeRate`
= 10,000 tenth-bips (10%) (`LoanBrokerSet.cpp:24-25`;
`Protocol.h:137-139`); `sfCoverRateMinimum` or
`sfCoverRateLiquidation` outside 0..`maxCoverRate` =
100,000 tenth-bips (100%) (`LoanBrokerSet.cpp:26-29`;
`Protocol.h:145-146`); `sfDebtMaximum` outside
0..`maxMPTokenAmount` = 0x7FFF'FFFF'FFFF'FFFF
(`LoanBrokerSet.cpp:30-32`; `Protocol.h:257`).
[FAKTA] `validNumericRange` passes when the field is
absent and otherwise requires min <= value <= max, with
min defaulting to zero (`Transactor.h:439-444`), so every
range above is inclusive at both ends.
[FAKTA] When modifying (sfLoanBrokerID present), the
fixed fields `sfManagementFeeRate`,
`sfCoverRateMinimum`, and `sfCoverRateLiquidation` must
not be specified, and a zero broker ID is invalid
(`LoanBrokerSet.cpp:34-45`). A zero `sfVaultID` is
invalid in both modes (`LoanBrokerSet.cpp:47-51`).
Finally the two cover rates, each defaulting to zero when
absent, must be both zero or both non-zero
(`LoanBrokerSet.cpp:53-62`). Otherwise preflight returns
`tesSUCCESS` (`LoanBrokerSet.cpp:64`).
[ANALISIS] Consequences of the ordering and defaults: on
create, supplying exactly one cover rate is invalid even
though each field is individually optional; on modify,
the fixed-field ban makes the both-zero cover check pass
trivially. `sfData` and `sfDebtMaximum` are the only
fields a modify may carry besides the IDs.

## A3. Value fields (no base-fee scaling)

[FAKTA] `getValueFields` returns exactly one field,
`sfDebtMaximum` (`LoanBrokerSet.cpp:67-74`). It is used
in preclaim for the representability check (A4); no other
numeric field is precision-checked against the vault
asset. [ANALISIS] With no `calculateBaseFee` override
(A1), creating a broker costs the normal fee regardless
of rates or debt maximum; the reserve consequence of
creation is enforced in apply, not in the fee (A6).

## A4. Preclaim

[FAKTA] Preclaim checks, in source order: a missing
vault returns `tecNO_ENTRY` (140)
(`LoanBrokerSet.cpp:84-89`; `include/xrpl/protocol/TER.h:306`);
a sender who is not the vault owner returns
`tecNO_PERMISSION` (139) (`LoanBrokerSet.cpp:92-96`;
`TER.h:305`). This vault-owner check applies to both
create and modify.
[FAKTA] On modify: a missing broker returns
`tecNO_ENTRY` (`LoanBrokerSet.cpp:102-107`); a vault ID
differing from the broker's stored vault returns
`tecNO_PERMISSION` — the vault cannot be changed
(`LoanBrokerSet.cpp:108-113`); a sender who is not the
broker owner returns `tecNO_PERMISSION`
(`LoanBrokerSet.cpp:114-118`); and a non-zero
`sfDebtMaximum` below the broker's current `sfDebtTotal`
returns `tecLIMIT_EXCEEDED` (195)
(`LoanBrokerSet.cpp:120-130`; `TER.h:361`).
[ANALISIS] A debt maximum of exactly the current total
passes, and zero passes at any total, so zero acts as
"no maximum" rather than "no debt allowed" here.
[FAKTA] On create instead: `canAddHolding` for the vault
asset and a freeze check on the vault pseudo-account
pass their results through unchanged
(`LoanBrokerSet.cpp:132-143`). Neither check runs on
modify.
[FAKTA] Finally, in both modes, each value field (only
`sfDebtMaximum`, A3) that is present must be exactly
representable as the vault asset type, else
`tecPRECISION_LOSS` (197) (`LoanBrokerSet.cpp:145-157`;
`TER.h:363`) — commented as mostly relevant for integral
(non-IOU) asset types. Success returns `tesSUCCESS`
(`LoanBrokerSet.cpp:159`).

## A5. Apply: modify path

[FAKTA] `doApply` with `sfLoanBrokerID` present peeks
the broker; missing returns `tefBAD_LEDGER` as a
coverage-excluded impossibility
(`LoanBrokerSet.cpp:168-179`). A missing vault (read via
the broker's stored vault ID) returns `tecINTERNAL`
(144), also coverage-excluded
(`LoanBrokerSet.cpp:181-183`; `TER.h:310`).
[FAKTA] Only `sfData` and `sfDebtMaximum` are written,
each only when present in the transaction; the broker is
then updated and associated with the vault asset
(`LoanBrokerSet.cpp:185-194`). [ANALISIS] Absent fields
keep their stored values, and no rate, owner, vault, or
cover field can change through this path — consistent
with the preflight fixed-field ban (A2).

## A6. Apply: create path

[FAKTA] `doApply` without `sfLoanBrokerID` re-reads the
vault and peeks the sender account; either missing
returns `tefBAD_LEDGER` as a coverage-excluded
impossibility (`LoanBrokerSet.cpp:196-221`). The new
broker object is keyed by sender account and transaction
sequence (`LoanBrokerSet.cpp:222-223`) and directory-
linked under both the owner and the vault pseudo-account
(the latter via `sfVaultNode`), failures passing through
(`LoanBrokerSet.cpp:225-228`).
[FAKTA] The owner count increases by two — one for the
broker object, one for its pseudo-account — and if the
prior balance is below the reserve for the new owner
count, apply returns `tecINSUFFICIENT_RESERVE` (141)
(`LoanBrokerSet.cpp:230-235`; `TER.h:307`). A
pseudo-account is then created for the broker key with
`sfLoanBrokerID` back-reference, its error passing
through (`LoanBrokerSet.cpp:237-242`), and an empty
holding of the vault asset is added for it, failure
passing through (`LoanBrokerSet.cpp:244-246`).
[FAKTA] Fields are initialized: sequence, vault ID,
owner, pseudo-account ID, and `sfLoanSequence` = 1 (loan
indexing starts at 1); `sfData`, `sfManagementFeeRate`,
`sfDebtMaximum`, `sfCoverRateMinimum`, and
`sfCoverRateLiquidation` are set only when present,
otherwise keeping ledger-entry defaults
(`LoanBrokerSet.cpp:248-264`;
`ledger_entries.macro:535-552`). The broker is inserted
and associated with the vault asset
(`LoanBrokerSet.cpp:266-268`). Both paths return
`tesSUCCESS` (`LoanBrokerSet.cpp:271`).
[ESTIMASI] Synthetic reserve example: prior balance 19
against a required reserve of 20 fails with
`tecINSUFFICIENT_RESERVE`; exactly 20 passes that check.

## A7. Result codes and negative cases

[FAKTA] Malformed: `temINVALID` for every preflight
range, fixed-field, zero-ID, and cover-pair violation,
plus `temINVALID_FLAG` for any specific flag bit and the
feature-gate disable (A1, A2). Claimable:
`tecNO_ENTRY` (missing vault or broker),
`tecNO_PERMISSION` (not vault owner, vault change, not
broker owner), `tecLIMIT_EXCEEDED` (debt maximum below
current total), create-only holding/freeze passthroughs,
and `tecPRECISION_LOSS` (A4). Apply: `tefBAD_LEDGER`
impossibilities, `tecINTERNAL` for a vanished vault on
modify, directory-link, pseudo-account, and holding
passthroughs, and `tecINSUFFICIENT_RESERVE` (A5, A6).
[ANALISIS] Negative space: LoanBrokerSet never moves
funds or cover — it only creates/configures the broker
object and an empty holding; it never checks cover
balance against the cover rates it sets; and on modify
it never re-checks holding eligibility or vault freeze,
so a frozen vault asset does not block a data or
debt-maximum update through this transaction.

## A8. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a
  ledger, or prove `canAddHolding`, `checkFrozen`,
  `dirLink`, `createPseudoAccount`, `addEmptyHolding`,
  reserve computation, or `associateAsset` internals.
- Boundary and reserve examples are synthetic inputs
  exercising the cited comparisons, not observed values.
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
