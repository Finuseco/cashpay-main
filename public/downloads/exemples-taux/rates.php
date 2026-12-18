<?php
// CashPay All : taux de change en temps réel (lecture seule).
// Usage : php rates.php CD
// Documentation : https://developer.cashpay-all.com/dev/api/exchange
$base    = getenv('CASHPAY_RATES_URL') ?: 'https://api.cashpay-all.com/api/v1/b2b/exchange/rates';
$apiKey  = getenv('CASHPAY_API_KEY') ?: '';   // seulement si votre route l'exige
$country = $argv[1] ?? 'CD';

$headers = ['Accept: application/json'];
if ($apiKey !== '') { $headers[] = 'Authorization: Bearer ' . $apiKey; }

$ch = curl_init($base . '?' . http_build_query(['country' => $country]));
curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_HTTPHEADER => $headers, CURLOPT_TIMEOUT => 10]);
$body = curl_exec($ch);
$code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($body === false || $code !== 200) { fwrite(STDERR, "Erreur HTTP $code\n"); exit(1); }
$data = json_decode($body, true);
if (empty($data['success']) || empty($data['rates'])) { fwrite(STDERR, "Aucun taux pour ce pays\n"); exit(1); }

echo "{$data['country']} {$data['local_currency']} {$data['last_updated']}\n";
print_r($data['rates']);
