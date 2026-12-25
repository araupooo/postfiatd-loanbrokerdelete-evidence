# Claim index — LoanBrokerDelete

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanBrokerDelete.cpp/.h are
transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttLOAN_BROKER_DELETE=75 delegatable, LoanBrokerID required (A1) | transactions.macro:972-977; tx_format_type75_delegatable_required_id | format | verified |
| Lending feature off (A1) | transactions.macro:972-975; feature_lending_protocol_off_disabled | temDISABLED | verified |
| Lending dependencies off (A1) | LoanBrokerDelete.cpp:9-13; feature_lending_deps_off_disabled | temDISABLED | verified |
| Universal flags only ok (A1) | TxFlags.h:62-63; Transactor.cpp:303-306; flags_universal_only_ok | tesSUCCESS | verified |
| Specific flag bit invalid (A1) | LoanBrokerDelete.h:8-28; TxFlags.h:62-63; flags_specific_bit_invalid | temINVALID_FLAG | verified |
| Zero LoanBrokerID (A2) | LoanBrokerDelete.cpp:18-19; preflight_zero_broker_id_invalid | temINVALID | verified |
| Non-zero LoanBrokerID (A2) | LoanBrokerDelete.cpp:18-21; preflight_nonzero_broker_id_ok | tesSUCCESS | verified |
| Broker ID boundary values (A2) | LoanBrokerDelete.cpp:18-21; preflight_broker_id_boundary_values_ok | tesSUCCESS | verified |
| Missing broker (A3) | LoanBrokerDelete.cpp:32-37; TER.h:306; preclaim_missing_broker_no_entry | tecNO_ENTRY | verified |
| Not owner (A3) | LoanBrokerDelete.cpp:39-45; TER.h:305; preclaim_not_owner_no_permission | tecNO_PERMISSION | verified |
| Owner, clean broker (A3) | LoanBrokerDelete.cpp:32-96; preclaim_owner_clean_success | tesSUCCESS | verified |
| Owner count one (A3) | LoanBrokerDelete.cpp:46-50; TER.h:317; preclaim_owner_count_one_obligations | tecHAS_OBLIGATIONS | verified |
| Owner count large (A3) | LoanBrokerDelete.cpp:46-50; preclaim_owner_count_large_obligations | tecHAS_OBLIGATIONS | verified |
| Missing vault (A3) | LoanBrokerDelete.cpp:52-59; preclaim_missing_vault_bad_ledger | tefBAD_LEDGER | verified |
| Debt rounds non-zero (A4) | LoanBrokerDelete.cpp:63-81; preclaim_debt_rounded_nonzero_obligations | tecHAS_OBLIGATIONS | verified |
| Debt dust rounds to zero (A4) | LoanBrokerDelete.cpp:68-81; preclaim_debt_dust_rounds_to_zero_ok | tesSUCCESS | verified |
| Debt exact scale unit (A4) | LoanBrokerDelete.cpp:70-78; preclaim_debt_exact_scale_unit_obligations | tecHAS_OBLIGATIONS | verified |
| Debt zero skips rounding (A4) | LoanBrokerDelete.cpp:63-64; preclaim_debt_zero_skips_rounding_ok | tesSUCCESS | verified |
| Negative debt rounded non-zero (A4) | LoanBrokerDelete.cpp:63-78; preclaim_debt_negative_rounded_nonzero_obligations | tecHAS_OBLIGATIONS | verified |
| Negative debt dust (A4) | LoanBrokerDelete.cpp:68-81; preclaim_debt_negative_dust_rounds_to_zero_ok | tesSUCCESS | verified |
| Cover positive, owner deep-frozen (A4) | LoanBrokerDelete.cpp:83-94; preclaim_cover_positive_owner_deep_frozen_passthrough | passthrough | verified |
| Cover positive, owner not frozen (A4) | LoanBrokerDelete.cpp:87-96; preclaim_cover_positive_owner_not_frozen_ok | tesSUCCESS | verified |
| Cover zero skips freeze check (A4) | LoanBrokerDelete.cpp:87; preclaim_cover_zero_frozen_check_skipped | tesSUCCESS | verified |
| Cover negative skips freeze check (A4) | LoanBrokerDelete.cpp:87; preclaim_cover_negative_frozen_check_skipped | tesSUCCESS | verified |
| Order missing before owner (A3) | LoanBrokerDelete.cpp:32-45; preclaim_order_missing_before_owner | tecNO_ENTRY | verified |
| Order owner before owner count (A3) | LoanBrokerDelete.cpp:41-50; preclaim_order_owner_before_owner_count | tecNO_PERMISSION | verified |
| Order owner count before vault (A3) | LoanBrokerDelete.cpp:46-59; preclaim_order_owner_count_before_vault | tecHAS_OBLIGATIONS | verified |
| Order vault before debt (A3) | LoanBrokerDelete.cpp:52-64; preclaim_order_vault_before_debt | tefBAD_LEDGER | verified |
| Order debt before cover freeze (A4) | LoanBrokerDelete.cpp:63-94; preclaim_order_debt_before_cover_freeze | tecHAS_OBLIGATIONS | verified |
| Order owner count before debt/freeze (A3) | LoanBrokerDelete.cpp:46-94; preclaim_order_owner_count_before_debt_and_freeze | tecHAS_OBLIGATIONS | verified |
| Apply missing broker (A5) | LoanBrokerDelete.cpp:107-109; apply_missing_broker_bad_ledger | tefBAD_LEDGER | verified |
| Apply missing vault (A5) | LoanBrokerDelete.cpp:110-113; apply_missing_vault_bad_ledger | tefBAD_LEDGER | verified |
| Dir remove owner fails (A5) | LoanBrokerDelete.cpp:119-126; apply_dir_remove_owner_fail_bad_ledger | tefBAD_LEDGER | verified |
| Dir remove vault fails (A5) | LoanBrokerDelete.cpp:127-134; apply_dir_remove_vault_fail_bad_ledger | tefBAD_LEDGER | verified |
| Order dir owner before dir vault (A5) | LoanBrokerDelete.cpp:119-134; apply_order_dir_owner_before_dir_vault | tefBAD_LEDGER | verified |
| Cover send failure passthrough (A5) | LoanBrokerDelete.cpp:139-147; apply_cover_send_failure_passthrough | passthrough | verified |
| Cover zero send still attempted (A5) | LoanBrokerDelete.cpp:136-147; apply_cover_zero_send_still_attempted | send 0 | verified |
| Cover sent to owner, fee waived (A5) | LoanBrokerDelete.cpp:139-146; apply_cover_positive_sent_to_owner_fee_waived | send cover | verified |
| Remove empty holding passthrough (A5) | LoanBrokerDelete.cpp:149-150; apply_remove_empty_holding_passthrough | passthrough | verified |
| Order send before remove holding (A5) | LoanBrokerDelete.cpp:139-150; apply_order_send_before_remove_holding | passthrough | verified |
| Pseudo-account missing (A6) | LoanBrokerDelete.cpp:152-154; apply_pseudo_account_missing_bad_ledger | tefBAD_LEDGER | verified |
| Pseudo balance obligations (A6) | LoanBrokerDelete.cpp:158-162; apply_pseudo_balance_obligations | tecHAS_OBLIGATIONS | verified |
| Pseudo owner count obligations (A6) | LoanBrokerDelete.cpp:163-168; apply_pseudo_owner_count_obligations | tecHAS_OBLIGATIONS | verified |
| Pseudo directory obligations (A6) | LoanBrokerDelete.cpp:169-174; apply_pseudo_directory_obligations | tecHAS_OBLIGATIONS | verified |
| Order pseudo balance before count/dir (A6) | LoanBrokerDelete.cpp:158-174; apply_order_pseudo_balance_before_count_and_dir | tecHAS_OBLIGATIONS | verified |
| Owner missing after erasure (A6) | LoanBrokerDelete.cpp:176-183; apply_owner_missing_after_erasure_bad_ledger | tefBAD_LEDGER | verified |
| Owner count decreases by two (A6) | LoanBrokerDelete.cpp:185-187; apply_owner_count_decreases_by_two | -2 | verified |
| Apply success effects in order (A6) | LoanBrokerDelete.cpp:119-192; apply_success_effects_in_source_order | tesSUCCESS | verified |
