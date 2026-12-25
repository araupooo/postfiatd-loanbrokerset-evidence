# Claim index — LoanBrokerSet

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanBrokerSet.cpp/.h are
transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttLOAN_BROKER_SET=74 delegatable, sfVaultID required (A1) | transactions.macro:955-966; tx_format_type74_delegatable_required_vault | format | verified |
| Lending dependencies off (A1) | LoanBrokerSet.cpp:9-13; feature_lending_deps_off_disabled | temDISABLED | verified |
| No specific flags, universal mask only (A1) | LoanBrokerSet.h:8-31; Transactor.h:297-299; TxFlags.h:62-63; flags_universal_only_no_specific_flags | temINVALID_FLAG | verified |
| Data at 256 max (A2) | LoanBrokerSet.cpp:21-23; Protocol.h:261; preflight_data_at_max_ok | tesSUCCESS | verified |
| Data over max (A2) | LoanBrokerSet.cpp:21-23; preflight_data_over_max_invalid | temINVALID | verified |
| Data empty/absent (A2) | LoanBrokerSet.cpp:21-23; preflight_data_empty_or_absent_ok | tesSUCCESS | verified |
| Management fee at 10,000 max (A2) | LoanBrokerSet.cpp:24-25; Protocol.h:137-139; preflight_mgmt_fee_at_max_ok | tesSUCCESS | verified |
| Management fee over max (A2) | LoanBrokerSet.cpp:24-25; preflight_mgmt_fee_over_max_invalid | temINVALID | verified |
| Cover minimum over max (A2) | LoanBrokerSet.cpp:26-27; Protocol.h:145-146; preflight_cover_min_over_max_invalid | temINVALID | verified |
| Cover liquidation over max (A2) | LoanBrokerSet.cpp:28-29; preflight_cover_liq_over_max_invalid | temINVALID | verified |
| Cover rates at 100,000 max (A2) | LoanBrokerSet.cpp:26-29; preflight_cover_rates_at_max_ok | tesSUCCESS | verified |
| Debt maximum negative (A2) | LoanBrokerSet.cpp:30-32; Transactor.h:439-444; preflight_debt_max_negative_invalid | temINVALID | verified |
| Debt maximum at cap (A2) | LoanBrokerSet.cpp:30-32; Protocol.h:257; preflight_debt_max_at_cap_ok | tesSUCCESS | verified |
| Debt maximum over cap (A2) | LoanBrokerSet.cpp:30-32; preflight_debt_max_over_cap_invalid | temINVALID | verified |
| Modify with fixed mgmt fee (A2) | LoanBrokerSet.cpp:34-41; preflight_modify_fixed_mgmt_invalid | temINVALID | verified |
| Modify with fixed cover minimum (A2) | LoanBrokerSet.cpp:38-41; preflight_modify_fixed_cover_min_invalid | temINVALID | verified |
| Modify with fixed cover liquidation (A2) | LoanBrokerSet.cpp:38-41; preflight_modify_fixed_cover_liq_invalid | temINVALID | verified |
| Modify zero broker ID (A2) | LoanBrokerSet.cpp:43-44; preflight_modify_zero_broker_id_invalid | temINVALID | verified |
| Modify data+debt maximum only (A2) | LoanBrokerSet.cpp:34-64; preflight_modify_data_and_debt_max_ok | tesSUCCESS | verified |
| Zero vault ID both modes (A2) | LoanBrokerSet.cpp:47-51; preflight_zero_vault_id_invalid | temINVALID | verified |
| Cover minimum only non-zero (A2) | LoanBrokerSet.cpp:53-62; preflight_cover_min_only_nonzero_invalid | temINVALID | verified |
| Cover liquidation only non-zero (A2) | LoanBrokerSet.cpp:53-62; preflight_cover_liq_only_nonzero_invalid | temINVALID | verified |
| Cover both zero (A2) | LoanBrokerSet.cpp:53-64; preflight_cover_both_zero_ok | tesSUCCESS | verified |
| Cover both non-zero (A2) | LoanBrokerSet.cpp:53-64; preflight_cover_both_nonzero_ok | tesSUCCESS | verified |
| Order ranges before modify fixed-field (A2) | LoanBrokerSet.cpp:24-44; preflight_order_ranges_before_modify_fixed | temINVALID | verified |
| Missing vault (A4) | LoanBrokerSet.cpp:84-89; TER.h:306; preclaim_missing_vault_no_entry | tecNO_ENTRY | verified |
| Not vault owner (A4) | LoanBrokerSet.cpp:92-96; TER.h:305; preclaim_not_vault_owner_no_permission | tecNO_PERMISSION | verified |
| Modify missing broker (A4) | LoanBrokerSet.cpp:102-107; preclaim_modify_missing_broker_no_entry | tecNO_ENTRY | verified |
| Modify vault mismatch (A4) | LoanBrokerSet.cpp:108-113; preclaim_modify_vault_mismatch_no_permission | tecNO_PERMISSION | verified |
| Modify not broker owner (A4) | LoanBrokerSet.cpp:114-118; preclaim_modify_not_broker_owner_no_permission | tecNO_PERMISSION | verified |
| Debt maximum below debt total (A4) | LoanBrokerSet.cpp:120-130; TER.h:361; preclaim_modify_debt_max_below_total_limit | tecLIMIT_EXCEEDED | verified |
| Debt maximum equal to total (A4) | LoanBrokerSet.cpp:124-130; preclaim_modify_debt_max_equal_total_ok | tesSUCCESS | verified |
| Debt maximum zero unlimited (A4) | LoanBrokerSet.cpp:124; preclaim_modify_debt_max_zero_unlimited_ok | tesSUCCESS | verified |
| Create canAddHolding passthrough (A4) | LoanBrokerSet.cpp:132-135; preclaim_create_can_add_holding_passthrough | passthrough | verified |
| Create vault frozen passthrough (A4) | LoanBrokerSet.cpp:137-142; preclaim_create_vault_frozen_passthrough | passthrough | verified |
| Create checks skipped on modify (A4) | LoanBrokerSet.cpp:98-143; preclaim_create_checks_skipped_on_modify | tesSUCCESS | verified |
| Precision loss value field (A3/A4) | LoanBrokerSet.cpp:67-74,145-157; TER.h:363; preclaim_precision_loss_value_field | tecPRECISION_LOSS | verified |
| Order vault owner before broker (A4) | LoanBrokerSet.cpp:92-107; preclaim_order_owner_before_broker_checks | tecNO_PERMISSION | verified |
| Create preclaim ok (A4) | LoanBrokerSet.cpp:132-159; preclaim_create_ok | tesSUCCESS | verified |
| Modify preclaim ok (A4) | LoanBrokerSet.cpp:98-159; preclaim_modify_ok | tesSUCCESS | verified |
| Apply modify missing broker (A5) | LoanBrokerSet.cpp:168-179; apply_modify_missing_broker_bad_ledger | tefBAD_LEDGER | verified |
| Apply modify missing vault (A5) | LoanBrokerSet.cpp:181-183; TER.h:310; apply_modify_missing_vault_internal | tecINTERNAL | verified |
| Apply modify writes data+debt max (A5) | LoanBrokerSet.cpp:185-194; apply_modify_data_and_debt_max_only | updated | verified |
| Apply modify absent fields unchanged (A5) | LoanBrokerSet.cpp:187-194; apply_modify_absent_fields_unchanged | unchanged | verified |
| Apply create missing vault (A6) | LoanBrokerSet.cpp:196-208; apply_create_missing_vault_bad_ledger | tefBAD_LEDGER | verified |
| Apply create missing owner account (A6) | LoanBrokerSet.cpp:213-221; apply_create_missing_owner_bad_ledger | tefBAD_LEDGER | verified |
| Apply create dir-link passthroughs (A6) | LoanBrokerSet.cpp:225-228; apply_create_dir_link_failures_passthrough | passthrough | verified |
| Apply create reserve boundary (A6) | LoanBrokerSet.cpp:230-235; TER.h:307; apply_create_insufficient_reserve | tecINSUFFICIENT_RESERVE | verified |
| Apply create pseudo/holding passthrough (A6) | LoanBrokerSet.cpp:237-246; apply_create_pseudo_and_holding_passthrough | passthrough | verified |
| Apply create init fields/defaults (A6) | LoanBrokerSet.cpp:248-268; ledger_entries.macro:535-552; apply_create_init_fields_and_defaults | inserted, seq 1 | verified |
