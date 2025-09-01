import os, requests, sqlite3, time
from flask import Flask, request, jsonify

app = Flask(__name__)

PAYSTACK_SECRET_KEY = os.environ.get("PAYSTACK_SECRET_KEY", "")
EXPECTED_AMOUNT_KOBO = os.environ.get("EXPECTED_AMOUNT_KOBO", "")
EXPECTED_CURRENCY = os.environ.get("EXPECTED_CURRENCY", "NGN")

DB_PATH = os.environ.get("DB_PATH", "payments.db")

def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference TEXT UNIQUE,
            email TEXT,
            amount INTEGER,
            currency TEXT,
            status TEXT,
            verified_at INTEGER
        )
    """)
    return con

@app.get("/")
def root():
    return jsonify(ok=True, name="GO CBT VERIFY", version="1.0.0")

@app.post("/api/verify")
def verify():
    email = (request.json or {}).get("email","").strip().lower()
    ref   = (request.json or {}).get("token","").strip()
    if not email or not ref:
        return jsonify(valid=False)

    r = requests.get(f"https://api.paystack.co/transaction/verify/{ref}",
                     headers={"Authorization": f"Bearer {PAYSTACK_SECRET_KEY}"})
    data = r.json()

    paid = (data.get("data") or {}).get("status") == "success"
    paid_email = ((data.get("data") or {}).get("customer") or {}).get("email","").lower()
    amount = int((data.get("data") or {}).get("amount", 0))  # kobo
    currency = (data.get("data") or {}).get("currency", "NGN")

    amount_ok = True
    if EXPECTED_AMOUNT_KOBO:
        amount_ok = amount >= int(EXPECTED_AMOUNT_KOBO)

    ok = paid and amount_ok and (paid_email == email) and (currency == EXPECTED_CURRENCY)

    try:
        with db() as con:
            con.execute("INSERT OR REPLACE INTO transactions(reference,email,amount,currency,status,verified_at) VALUES (?,?,?,?,?,?)",
                        (ref, email, amount, currency, "success" if ok else "fail", int(time.time())))
            con.commit()
    except Exception as e:
        print("DB log error:", e)

    return jsonify(valid=bool(ok))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")))
