/* Configuration de la page « Taux de change en temps réel ».
   endpoint : URL de la route publique en lecture seule qui renvoie les taux.
   La page appelle  <endpoint>?country=XX  (GET, sans clé, sans corps de requête).
   Format de réponse attendu (identique à la documentation développeur) :
   { "success": true, "country": "CD", "local_currency": "CDF",
     "last_updated": "2026-12-18T11:00:00.000Z",
     "rates": { "USD_CDF": 2870, "CDF_USD": 0.000348, "EUR_CDF": 3100, ... } }
   Un pays sans taux (success:false ou rates vide) n'est pas affiché dans la liste. */
window.CASHPAY_RATES = {
    endpoint: '',            // <-- à renseigner : URL de votre route publique de taux
    param: 'country',
    refreshMs: 30000,        // rafraîchissement automatique
    probeConcurrency: 6,     // vérifications simultanées au chargement
    cacheMs: 300000          // durée du cache de disponibilité (sessionStorage)
};
