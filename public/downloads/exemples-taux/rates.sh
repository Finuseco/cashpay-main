#!/usr/bin/env bash
# CashPay All : taux de change en temps réel (lecture seule)
# Usage : ./rates.sh CD        (code pays ISO à 2 lettres)
# Documentation : https://developer.cashpay-all.com/dev/api/exchange
BASE_URL="${CASHPAY_RATES_URL:-https://api.cashpay-all.com/api/v1/b2b/exchange/rates}"
COUNTRY="${1:-CD}"
AUTH=()
[ -n "$CASHPAY_API_KEY" ] && AUTH=(-H "Authorization: Bearer $CASHPAY_API_KEY")   # seulement si votre route l'exige

curl -sS -G "$BASE_URL" --data-urlencode "country=$COUNTRY" -H "Accept: application/json" "${AUTH[@]}"
echo
