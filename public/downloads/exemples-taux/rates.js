// CashPay All : taux de change en temps réel (Node 18+ ou navigateur). Lecture seule.
// Documentation : https://developer.cashpay-all.com/dev/api/exchange
const BASE_URL = process.env.CASHPAY_RATES_URL || 'https://api.cashpay-all.com/api/v1/b2b/exchange/rates';
const API_KEY = process.env.CASHPAY_API_KEY || ''; // seulement si votre route l'exige

async function getRates(country) {
  const url = `${BASE_URL}?country=${encodeURIComponent(country)}`;
  const headers = { Accept: 'application/json' };
  if (API_KEY) headers.Authorization = `Bearer ${API_KEY}`;
  const res = await fetch(url, { headers });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = await res.json();
  if (!data.success || !data.rates) throw new Error('Aucun taux pour ce pays');
  return data; // { country, local_currency, last_updated, rates: { USD_CDF: 2870, ... } }
}

// Convertit un montant : 100 EUR -> CDF  =>  100 * rates.EUR_CDF
function convert(data, amount, from, to) {
  const r = data.rates;
  if (r[`${from}_${to}`] != null) return amount * r[`${from}_${to}`];
  if (r[`${to}_${from}`]) return amount / r[`${to}_${from}`];
  throw new Error('Conversion indisponible');
}

(async () => {
  const country = process.argv[2] || 'CD';
  const data = await getRates(country);
  console.log(`Pays ${data.country} · devise ${data.local_currency} · mis à jour ${data.last_updated}`);
  console.log(data.rates);
  // Exemple : console.log(convert(data, 100, 'USD', data.local_currency));
})().catch((e) => { console.error(e.message); process.exit(1); });
