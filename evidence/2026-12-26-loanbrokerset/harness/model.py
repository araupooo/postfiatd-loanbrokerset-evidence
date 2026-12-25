#!/usr/bin/env python3
"""Synthetic offline model of LoanBrokerSet branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Amounts are plain numbers."""
import hashlib, json, sys
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=74  # transactions.macro:955-966
LT_BROKER=0x0088  # ledger_entries.macro:535
TF_UNIVERSAL=0xC0000000  # TxFlags.h:62-63
TF_MASK=~TF_UNIVERSAL  # no getFlagsMask override: Transactor.h:297-299
MAX_DATA=256  # Protocol.h:261 maxDataPayloadLength
MAX_MGMT=10_000  # Protocol.h:137-139 maxManagementFeeRate (10%)
MAX_COVER=100_000  # Protocol.h:145-146 maxCoverRate (100%)
MAX_DEBT=0x7FFF_FFFF_FFFF_FFFF  # Protocol.h:257 maxMPTokenAmount

def gate(deps=True, flags=0):
    # LoanBrokerSet.cpp:9-13 checkExtraFeatures; base mask Transactor.h:297-299
    if not deps: return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(data_len=None, mgmt=None, cover_min=None, cover_liq=None,
              debt_max=None, broker_id=None, vault_id=1):
    # LoanBrokerSet.cpp:15-65, in source order. broker_id None = absent
    # (create); present (even 0) = modify. validNumericRange: absent ok,
    # else min<=v<=max (Transactor.h:439-444).
    if data_len is not None and data_len>0 and data_len>MAX_DATA:
        return "temINVALID"  # :21-23
    if mgmt is not None and not 0<=mgmt<=MAX_MGMT: return "temINVALID"  # :24-25
    if cover_min is not None and not 0<=cover_min<=MAX_COVER:
        return "temINVALID"  # :26-27
    if cover_liq is not None and not 0<=cover_liq<=MAX_COVER:
        return "temINVALID"  # :28-29
    if debt_max is not None and not 0<=debt_max<=MAX_DEBT:
        return "temINVALID"  # :30-32
    if broker_id is not None:  # modifying: :34-45
        if mgmt is not None or cover_min is not None or cover_liq is not None:
            return "temINVALID"  # fixed fields :38-41
        if broker_id==0: return "temINVALID"  # :43-44
    if vault_id==0: return "temINVALID"  # :47-51 (sfVaultID required)
    if ((cover_min or 0)==0) != ((cover_liq or 0)==0):
        return "temINVALID"  # both zero or both non-zero :53-62
    return "tesSUCCESS"  # :64

def preclaim(vault=True, vault_owner=True, broker_id=None, broker=True,
             vault_match=True, broker_owner=True, debt_max=None,
             debt_total=500, can_add="tesSUCCESS",
             vault_frozen="tesSUCCESS", representable=True):
    # LoanBrokerSet.cpp:76-160, in source order
    if not vault: return "tecNO_ENTRY"  # :84-89
    if not vault_owner: return "tecNO_PERMISSION"  # :92-96
    if broker_id is not None:  # updating :98-131
        if not broker: return "tecNO_ENTRY"  # :102-107
        if not vault_match: return "tecNO_PERMISSION"  # :108-113
        if not broker_owner: return "tecNO_PERMISSION"  # :114-118
        if debt_max is not None and debt_max!=0 and debt_max<debt_total:
            return "tecLIMIT_EXCEEDED"  # :120-130; 0 = unlimited, allowed
    else:  # creating :132-143
        if can_add!="tesSUCCESS": return can_add  # :134-135 passthrough
        if vault_frozen!="tesSUCCESS": return vault_frozen  # :137-142
    if not representable: return "tecPRECISION_LOSS"  # :145-157 value fields
    return "tesSUCCESS"  # :159

def apply_modify(broker=True, vault=True, data=None, debt_max=None,
                 old_data="old", old_debt_max=1000):
    # LoanBrokerSet.cpp:168-195; only sfData/sfDebtMaximum mutable
    if not broker: return "tefBAD_LEDGER"  # :171-179 impossible
    if not vault: return "tecINTERNAL"  # :181-183
    return (data if data is not None else old_data,
            debt_max if debt_max is not None else old_debt_max,
            "updated","asset-associated")  # :187-194

def apply_create(vault=True, owner_acct=True, dir_owner="tesSUCCESS",
                 dir_vault="tesSUCCESS", prior_balance=100, reserve=20,
                 pseudo="tesSUCCESS", holding="tesSUCCESS", data=None,
                 mgmt=None, debt_max=None, cover_min=None, cover_liq=None):
    # LoanBrokerSet.cpp:196-269, in source order
    if not vault: return "tefBAD_LEDGER"  # :200-208 impossible
    if not owner_acct: return "tefBAD_LEDGER"  # :213-221 impossible
    if dir_owner!="tesSUCCESS": return dir_owner  # :225-226
    if dir_vault!="tesSUCCESS": return dir_vault  # :227-228
    # owner count +2 (object + pseudo) then reserve check :230-235
    if prior_balance<reserve: return "tecINSUFFICIENT_RESERVE"
    if pseudo!="tesSUCCESS": return pseudo  # :237-240
    if holding!="tesSUCCESS": return holding  # :244-246 addEmptyHolding
    # init :249-264; optional fields set only when present, else defaults
    return ("inserted","asset-associated",2,1,data,mgmt,debt_max,
            cover_min,cover_liq)  # ownerCountDelta=2, sfLoanSequence=1

CASES=[]
def case(name,got,want): CASES.append((name,got,want))

case("tx_format_type74_delegatable_required_vault",
 (TX_TYPE,"delegatable","featureLendingProtocol","sfVaultID required",
  "createPseudoAcct|mayAuthorizeMPT"),
 (74,"delegatable","featureLendingProtocol","sfVaultID required",
  "createPseudoAcct|mayAuthorizeMPT"))
case("feature_lending_deps_off_disabled",gate(deps=False),"temDISABLED")
case("flags_universal_only_no_specific_flags",
 (gate(flags=TF_UNIVERSAL),gate(flags=0),gate(flags=0x00010000)),
 ("tesSUCCESS","tesSUCCESS","temINVALID_FLAG"))
case("preflight_data_at_max_ok",preflight(data_len=256),"tesSUCCESS")
case("preflight_data_over_max_invalid",preflight(data_len=257),"temINVALID")
case("preflight_data_empty_or_absent_ok",
 (preflight(data_len=0),preflight()),("tesSUCCESS",)*2)
case("preflight_mgmt_fee_at_max_ok",preflight(mgmt=10_000),"tesSUCCESS")
case("preflight_mgmt_fee_over_max_invalid",preflight(mgmt=10_001),"temINVALID")
case("preflight_cover_min_over_max_invalid",
 preflight(cover_min=100_001,cover_liq=1),"temINVALID")
case("preflight_cover_liq_over_max_invalid",
 preflight(cover_min=1,cover_liq=100_001),"temINVALID")
case("preflight_cover_rates_at_max_ok",
 preflight(cover_min=100_000,cover_liq=100_000),"tesSUCCESS")
case("preflight_debt_max_negative_invalid",preflight(debt_max=-1),"temINVALID")
case("preflight_debt_max_at_cap_ok",preflight(debt_max=MAX_DEBT),"tesSUCCESS")
case("preflight_debt_max_over_cap_invalid",
 preflight(debt_max=MAX_DEBT+1),"temINVALID")
case("preflight_modify_fixed_mgmt_invalid",
 preflight(broker_id=7,mgmt=100),"temINVALID")
case("preflight_modify_fixed_cover_min_invalid",
 preflight(broker_id=7,cover_min=100,cover_liq=100),"temINVALID")
case("preflight_modify_fixed_cover_liq_invalid",
 preflight(broker_id=7,cover_liq=100),"temINVALID")
case("preflight_modify_zero_broker_id_invalid",
 preflight(broker_id=0),"temINVALID")
case("preflight_modify_data_and_debt_max_ok",
 preflight(broker_id=7,data_len=10,debt_max=900),"tesSUCCESS")
case("preflight_zero_vault_id_invalid",
 (preflight(vault_id=0),preflight(broker_id=7,vault_id=0)),
 ("temINVALID",)*2)
case("preflight_cover_min_only_nonzero_invalid",
 preflight(cover_min=100),"temINVALID")
case("preflight_cover_liq_only_nonzero_invalid",
 preflight(cover_liq=100),"temINVALID")
case("preflight_cover_both_zero_ok",
 preflight(cover_min=0,cover_liq=0),"tesSUCCESS")
case("preflight_cover_both_nonzero_ok",
 preflight(cover_min=1,cover_liq=2),"tesSUCCESS")
case("preflight_order_ranges_before_modify_fixed",
 (preflight(broker_id=7,mgmt=99_999),preflight(broker_id=0,mgmt=100)),
 ("temINVALID",)*2)
case("preclaim_missing_vault_no_entry",preclaim(vault=False),"tecNO_ENTRY")
case("preclaim_not_vault_owner_no_permission",
 preclaim(vault_owner=False),"tecNO_PERMISSION")
case("preclaim_modify_missing_broker_no_entry",
 preclaim(broker_id=7,broker=False),"tecNO_ENTRY")
case("preclaim_modify_vault_mismatch_no_permission",
 preclaim(broker_id=7,vault_match=False),"tecNO_PERMISSION")
case("preclaim_modify_not_broker_owner_no_permission",
 preclaim(broker_id=7,broker_owner=False),"tecNO_PERMISSION")
case("preclaim_modify_debt_max_below_total_limit",
 preclaim(broker_id=7,debt_max=499,debt_total=500),"tecLIMIT_EXCEEDED")
case("preclaim_modify_debt_max_equal_total_ok",
 preclaim(broker_id=7,debt_max=500,debt_total=500),"tesSUCCESS")
case("preclaim_modify_debt_max_zero_unlimited_ok",
 preclaim(broker_id=7,debt_max=0,debt_total=500),"tesSUCCESS")
case("preclaim_create_can_add_holding_passthrough",
 preclaim(can_add="tecNO_AUTH"),"tecNO_AUTH")
case("preclaim_create_vault_frozen_passthrough",
 preclaim(vault_frozen="tecFROZEN"),"tecFROZEN")
case("preclaim_create_checks_skipped_on_modify",
 preclaim(broker_id=7,can_add="tecNO_AUTH",vault_frozen="tecFROZEN"),
 "tesSUCCESS")
case("preclaim_precision_loss_value_field",
 (preclaim(debt_max=1,representable=False),
  preclaim(broker_id=7,debt_max=900,representable=False)),
 ("tecPRECISION_LOSS",)*2)
case("preclaim_order_owner_before_broker_checks",
 preclaim(vault_owner=False,broker_id=7,broker=False),"tecNO_PERMISSION")
case("preclaim_create_ok",preclaim(),"tesSUCCESS")
case("preclaim_modify_ok",preclaim(broker_id=7,debt_max=900),"tesSUCCESS")
case("apply_modify_missing_broker_bad_ledger",
 apply_modify(broker=False),"tefBAD_LEDGER")
case("apply_modify_missing_vault_internal",
 apply_modify(vault=False),"tecINTERNAL")
case("apply_modify_data_and_debt_max_only",
 apply_modify(data="new",debt_max=900),
 ("new",900,"updated","asset-associated"))
case("apply_modify_absent_fields_unchanged",
 apply_modify(),("old",1000,"updated","asset-associated"))
case("apply_create_missing_vault_bad_ledger",
 apply_create(vault=False),"tefBAD_LEDGER")
case("apply_create_missing_owner_bad_ledger",
 apply_create(owner_acct=False),"tefBAD_LEDGER")
case("apply_create_dir_link_failures_passthrough",
 (apply_create(dir_owner="tecDIR_FULL"),
  apply_create(dir_vault="tecDIR_FULL")),("tecDIR_FULL",)*2)
case("apply_create_insufficient_reserve",
 (apply_create(prior_balance=19,reserve=20),
  apply_create(prior_balance=20,reserve=20)[0]),
 ("tecINSUFFICIENT_RESERVE","inserted"))
case("apply_create_pseudo_and_holding_passthrough",
 (apply_create(pseudo="tecDUPLICATE"),
  apply_create(holding="tecNO_AUTH")),("tecDUPLICATE","tecNO_AUTH"))
case("apply_create_init_fields_and_defaults",
 (apply_create(data="d",mgmt=100,debt_max=900,cover_min=5,cover_liq=6),
  apply_create()),
 (("inserted","asset-associated",2,1,"d",100,900,5,6),
  ("inserted","asset-associated",2,1,None,None,None,None,None)))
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
