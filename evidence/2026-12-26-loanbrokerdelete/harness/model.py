#!/usr/bin/env python3
"""Synthetic offline model of LoanBrokerDelete branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger. Amounts are plain numbers."""
import hashlib, json, sys
from decimal import Decimal, ROUND_DOWN
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=75  # transactions.macro:972-977
LT_LOAN_BROKER=0x0088  # ledger_entries.macro:535
TF_FULLY_CANONICAL=0x80000000; TF_INNER_BATCH=0x40000000
TF_UNIVERSAL=TF_FULLY_CANONICAL|TF_INNER_BATCH  # TxFlags.h:62-63
TF_MASK=~TF_UNIVERSAL  # base getFlagsMask, Transactor.cpp:303-306

def gate(feature=True, deps=True, flags=0):
    # transactions.macro:972-975; LoanBrokerDelete.cpp:9-13;
    # no getFlagsMask override (LoanBrokerDelete.h:8-28)
    if not feature: return "temDISABLED"
    if not deps: return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(broker_id=1):
    # LoanBrokerDelete.cpp:15-22
    if broker_id==0: return "temINVALID"
    return "tesSUCCESS"

def rounded_debt(debt, scale=2):
    # LoanBrokerDelete.cpp:68-71 roundToAsset towards_zero at scale
    q=Decimal(1).scaleb(-scale)
    return Decimal(str(debt)).quantize(q, rounding=ROUND_DOWN)

def preclaim(broker=True, owner=True, owner_count=0, vault=True,
             debt=0, scale=2, cover=0, frozen="tesSUCCESS"):
    # LoanBrokerDelete.cpp:24-97, in source order
    if not broker: return "tecNO_ENTRY"
    if not owner: return "tecNO_PERMISSION"
    if owner_count!=0: return "tecHAS_OBLIGATIONS"
    if not vault: return "tefBAD_LEDGER"
    if Decimal(str(debt))!=0 and rounded_debt(debt,scale)!=0:
        return "tecHAS_OBLIGATIONS"
    if cover>0 and frozen!="tesSUCCESS": return frozen
    return "tesSUCCESS"

def apply_flow(broker=True, vault=True, dir_owner=True, dir_vault=True,
               cover=50, send="tesSUCCESS", holding="tesSUCCESS",
               pseudo=True, pseudo_balance=0, pseudo_owner_count=0,
               pseudo_dir=False, owner=True, owner_count=10):
    # LoanBrokerDelete.cpp:99-193, in source order; effects recorded
    fx=[]
    if not broker: return ("tefBAD_LEDGER", tuple(fx))
    if not vault: return ("tefBAD_LEDGER", tuple(fx))
    if not dir_owner: return ("tefBAD_LEDGER", tuple(fx))
    fx.append("dirRemove:owner")
    if not dir_vault: return ("tefBAD_LEDGER", tuple(fx))
    fx.append("dirRemove:vaultPseudo")
    fx.append(f"accountSend:brokerPseudo->owner:{cover}:waiveFee")
    if send!="tesSUCCESS": return (send, tuple(fx))
    fx.append("removeEmptyHolding:brokerPseudo")
    if holding!="tesSUCCESS": return (holding, tuple(fx))
    if not pseudo: return ("tefBAD_LEDGER", tuple(fx))
    if pseudo_balance!=0: return ("tecHAS_OBLIGATIONS", tuple(fx))
    if pseudo_owner_count!=0: return ("tecHAS_OBLIGATIONS", tuple(fx))
    if pseudo_dir: return ("tecHAS_OBLIGATIONS", tuple(fx))
    fx.append("erase:brokerPseudo"); fx.append("erase:broker")
    if not owner: return ("tefBAD_LEDGER", tuple(fx))
    fx.append(f"ownerCount:{owner_count}->{owner_count-2}")
    fx.append("associateAsset:broker")
    return ("tesSUCCESS", tuple(fx))

CASES=[]
def case(name, got, want): CASES.append((name, got, want))

case("tx_format_type75_delegatable_required_id",
 (TX_TYPE, LT_LOAN_BROKER), (75, 0x0088))
case("feature_lending_protocol_off_disabled",
 gate(feature=False), "temDISABLED")
case("feature_lending_deps_off_disabled",
 gate(deps=False), "temDISABLED")
case("flags_universal_only_ok",
 (gate(flags=0), gate(flags=TF_FULLY_CANONICAL),
  gate(flags=TF_INNER_BATCH), gate(flags=TF_UNIVERSAL)),
 ("tesSUCCESS",)*4)
case("flags_specific_bit_invalid",
 (gate(flags=0x00010000), gate(flags=1), gate(flags=TF_UNIVERSAL|0x20000)),
 ("temINVALID_FLAG",)*3)
case("preflight_zero_broker_id_invalid", preflight(0), "temINVALID")
case("preflight_nonzero_broker_id_ok", preflight(12345), "tesSUCCESS")
case("preflight_broker_id_boundary_values_ok",
 (preflight(1), preflight(2**256-1)), ("tesSUCCESS",)*2)
case("preclaim_missing_broker_no_entry",
 preclaim(broker=False), "tecNO_ENTRY")
case("preclaim_not_owner_no_permission",
 preclaim(owner=False), "tecNO_PERMISSION")
case("preclaim_owner_clean_success", preclaim(), "tesSUCCESS")
case("preclaim_owner_count_one_obligations",
 preclaim(owner_count=1), "tecHAS_OBLIGATIONS")
case("preclaim_owner_count_large_obligations",
 preclaim(owner_count=1000), "tecHAS_OBLIGATIONS")
case("preclaim_missing_vault_bad_ledger",
 preclaim(vault=False), "tefBAD_LEDGER")
case("preclaim_debt_rounded_nonzero_obligations",
 (preclaim(debt="1.239"), str(rounded_debt("1.239"))),
 ("tecHAS_OBLIGATIONS", "1.23"))
case("preclaim_debt_dust_rounds_to_zero_ok",
 (preclaim(debt="0.009"), str(rounded_debt("0.009"))),
 ("tesSUCCESS", "0.00"))
case("preclaim_debt_exact_scale_unit_obligations",
 preclaim(debt="0.01"), "tecHAS_OBLIGATIONS")
case("preclaim_debt_zero_skips_rounding_ok",
 preclaim(debt=0, scale=0), "tesSUCCESS")
case("preclaim_debt_negative_rounded_nonzero_obligations",
 (preclaim(debt="-2.5"), str(rounded_debt("-2.5"))),
 ("tecHAS_OBLIGATIONS", "-2.50"))
case("preclaim_debt_negative_dust_rounds_to_zero_ok",
 (preclaim(debt="-0.001"), str(rounded_debt("-0.001"))),
 ("tesSUCCESS", "-0.00"))
case("preclaim_cover_positive_owner_deep_frozen_passthrough",
 preclaim(cover=10, frozen="tecFROZEN"), "tecFROZEN")
case("preclaim_cover_positive_owner_not_frozen_ok",
 preclaim(cover=10), "tesSUCCESS")
case("preclaim_cover_zero_frozen_check_skipped",
 preclaim(cover=0, frozen="tecFROZEN"), "tesSUCCESS")
case("preclaim_cover_negative_frozen_check_skipped",
 preclaim(cover=-5, frozen="tecFROZEN"), "tesSUCCESS")
case("preclaim_order_missing_before_owner",
 preclaim(broker=False, owner=False), "tecNO_ENTRY")
case("preclaim_order_owner_before_owner_count",
 preclaim(owner=False, owner_count=3), "tecNO_PERMISSION")
case("preclaim_order_owner_count_before_vault",
 preclaim(owner_count=3, vault=False), "tecHAS_OBLIGATIONS")
case("preclaim_order_vault_before_debt",
 preclaim(vault=False, debt="5"), "tefBAD_LEDGER")
case("preclaim_order_debt_before_cover_freeze",
 preclaim(debt="5", cover=10, frozen="tecFROZEN"),
 "tecHAS_OBLIGATIONS")
case("preclaim_order_owner_count_before_debt_and_freeze",
 preclaim(owner_count=1, debt="5", cover=10, frozen="tecFROZEN"),
 "tecHAS_OBLIGATIONS")
case("apply_missing_broker_bad_ledger",
 apply_flow(broker=False), ("tefBAD_LEDGER", ()))
case("apply_missing_vault_bad_ledger",
 apply_flow(vault=False), ("tefBAD_LEDGER", ()))
case("apply_dir_remove_owner_fail_bad_ledger",
 apply_flow(dir_owner=False), ("tefBAD_LEDGER", ()))
case("apply_dir_remove_vault_fail_bad_ledger",
 apply_flow(dir_vault=False),
 ("tefBAD_LEDGER", ("dirRemove:owner",)))
case("apply_order_dir_owner_before_dir_vault",
 apply_flow(dir_owner=False, dir_vault=False), ("tefBAD_LEDGER", ()))
case("apply_cover_send_failure_passthrough",
 apply_flow(send="tecINSUFFICIENT_FUNDS")[0], "tecINSUFFICIENT_FUNDS")
case("apply_cover_zero_send_still_attempted",
 apply_flow(cover=0)[1][2],
 "accountSend:brokerPseudo->owner:0:waiveFee")
case("apply_cover_positive_sent_to_owner_fee_waived",
 apply_flow(cover=75)[1][2],
 "accountSend:brokerPseudo->owner:75:waiveFee")
case("apply_remove_empty_holding_passthrough",
 apply_flow(holding="tecINTERNAL")[0], "tecINTERNAL")
case("apply_order_send_before_remove_holding",
 apply_flow(send="tecPATH_DRY", holding="tecINTERNAL")[0], "tecPATH_DRY")
case("apply_pseudo_account_missing_bad_ledger",
 apply_flow(pseudo=False)[0], "tefBAD_LEDGER")
case("apply_pseudo_balance_obligations",
 apply_flow(pseudo_balance=1)[0], "tecHAS_OBLIGATIONS")
case("apply_pseudo_owner_count_obligations",
 apply_flow(pseudo_owner_count=1)[0], "tecHAS_OBLIGATIONS")
case("apply_pseudo_directory_obligations",
 apply_flow(pseudo_dir=True)[0], "tecHAS_OBLIGATIONS")
case("apply_order_pseudo_balance_before_count_and_dir",
 apply_flow(pseudo_balance=1, pseudo_owner_count=1,
            pseudo_dir=True)[0], "tecHAS_OBLIGATIONS")
case("apply_owner_missing_after_erasure_bad_ledger",
 apply_flow(owner=False),
 ("tefBAD_LEDGER",
  ("dirRemove:owner", "dirRemove:vaultPseudo",
   "accountSend:brokerPseudo->owner:50:waiveFee",
   "removeEmptyHolding:brokerPseudo",
   "erase:brokerPseudo", "erase:broker")))
case("apply_owner_count_decreases_by_two",
 (apply_flow(owner_count=10)[1][-2],
  apply_flow(owner_count=2)[1][-2]),
 ("ownerCount:10->8", "ownerCount:2->0"))
case("apply_success_effects_in_source_order",
 apply_flow(),
 ("tesSUCCESS",
  ("dirRemove:owner", "dirRemove:vaultPseudo",
   "accountSend:brokerPseudo->owner:50:waiveFee",
   "removeEmptyHolding:brokerPseudo",
   "erase:brokerPseudo", "erase:broker",
   "ownerCount:10->8", "associateAsset:broker")))

def main():
    results=[{"case":n,"detail":"ok" if g==w else f"got {g!r} want {w!r}",
              "pass":g==w} for n,g,w in CASES]
    passed=sum(r["pass"] for r in results)
    digest=hashlib.sha256(json.dumps(results,sort_keys=True,
        separators=(",",":")).encode()).hexdigest()
    out={"pin":PIN,"passed":passed,"total":len(results),
         "overall_pass":passed==len(results),"digest":digest,"cases":results}
    json.dump(out,sys.stdout,indent=2,sort_keys=True); print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed",file=sys.stderr)
    print(f"digest: {digest}",file=sys.stderr)
    return 0 if out["overall_pass"] else 1
if __name__=="__main__": sys.exit(main())
