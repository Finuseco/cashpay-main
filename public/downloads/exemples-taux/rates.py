"""CashPay All : taux de change en temps réel (lecture seule).
Usage : python rates.py CD
Documentation : https://developer.cashpay-all.com/dev/api/exchange
"""
import os
import sys
import requests

BASE_URL = os.environ.get("CASHPAY_RATES_URL", "https://api.cashpay-all.com/api/v1/b2b/exchange/rates")
API_KEY = os.environ.get("CASHPAY_API_KEY", "")  # seulement si votre route l'exige


def get_rates(country: str) -> dict:
    headers = {"Accept": "application/json"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    r = requests.get(BASE_URL, params={"country": country}, headers=headers, timeout=10)
    r.raise_for_status()
    data = r.json()
    if not data.get("success") or not data.get("rates"):
        raise ValueError("Aucun taux pour ce pays")
    return data


def convert(data: dict, amount: float, src: str, dst: str) -> float:
    rates = data["rates"]
    if f"{src}_{dst}" in rates:
        return amount * rates[f"{src}_{dst}"]
    if f"{dst}_{src}" in rates:
        return amount / rates[f"{dst}_{src}"]
    raise ValueError("Conversion indisponible")


if __name__ == "__main__":
    code = sys.argv[1] if len(sys.argv) > 1 else "CD"
    d = get_rates(code)
    print(d["country"], d["local_currency"], d["last_updated"])
    print(d["rates"])
