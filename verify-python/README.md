# GO CBT VERIFY — Python/Flask

## Env
- PAYSTACK_SECRET_KEY
- EXPECTED_AMOUNT_KOBO (optional, in kobo)
- EXPECTED_CURRENCY (default NGN)

## Run (Windows PowerShell)
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
$env:PAYSTACK_SECRET_KEY="sk_test_xxx"
python app.py

## Test
curl -X POST http://localhost:3000/api/verify ^
  -H "Content-Type: application/json" ^
  -d "{\"email\":\"user@example.com\",\"token\":\"PAYSTACK_REFERENCE\"}"
