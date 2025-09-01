# GO CBT VERIFY — Node/Express

## Env
- PAYSTACK_SECRET_KEY
- EXPECTED_AMOUNT_KOBO (optional, in kobo)
- EXPECTED_CURRENCY (default NGN)

## Run
npm install
# Windows CMD:
set PAYSTACK_SECRET_KEY=sk_test_xxx
npm start

## Test
curl -X POST http://localhost:3000/api/verify ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"user@example.com\",\"token\":\"PAYSTACK_REFERENCE\"}"
