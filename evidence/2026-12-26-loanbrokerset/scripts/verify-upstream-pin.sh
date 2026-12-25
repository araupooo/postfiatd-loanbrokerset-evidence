#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "LoanBrokerSet::checkExtraFeatures" src/xrpld/app/tx/detail/LoanBrokerSet.cpp
grep -n "LoanBrokerSet::preflight" src/xrpld/app/tx/detail/LoanBrokerSet.cpp
grep -n "LoanBrokerSet::getValueFields" src/xrpld/app/tx/detail/LoanBrokerSet.cpp
grep -n "LoanBrokerSet::preclaim" src/xrpld/app/tx/detail/LoanBrokerSet.cpp
grep -n "LoanBrokerSet::doApply" src/xrpld/app/tx/detail/LoanBrokerSet.cpp
grep -n "TRANSACTION(ttLOAN_BROKER_SET, 74, LoanBrokerSet," include/xrpl/protocol/detail/transactions.macro
grep -n "tfUniversalMask                    = ~tfUniversal" include/xrpl/protocol/TxFlags.h
grep -n "maxCoverRate = percentageToTenthBips(100)" include/xrpl/protocol/Protocol.h
grep -n "tecPRECISION_LOSS = 197" include/xrpl/protocol/TER.h
grep -n "LEDGER_ENTRY(ltLOAN_BROKER, 0x0088" include/xrpl/protocol/detail/ledger_entries.macro
echo "UPSTREAM PIN CHECK PASS"
