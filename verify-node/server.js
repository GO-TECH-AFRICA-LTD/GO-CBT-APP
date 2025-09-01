import express from "express";
import cors from "cors";
import morgan from "morgan";
import fetch from "node-fetch";

const app = express();
const PORT = process.env.PORT || 3000;

const PAYSTACK_SECRET_KEY = process.env.PAYSTACK_SECRET_KEY || "";
const EXPECTED_AMOUNT_KOBO = process.env.EXPECTED_AMOUNT_KOBO || "";
const EXPECTED_CURRENCY = process.env.EXPECTED_CURRENCY || "NGN";

if (!PAYSTACK_SECRET_KEY) {
  console.warn("[WARN] PAYSTACK_SECRET_KEY not set.");
}

app.use(morgan("tiny"));
app.use(express.json());
app.use(cors());

app.get("/", (_req, res) => res.json({ ok: true, name: "GO CBT VERIFY", version: "1.0.0" }));

app.post("/api/verify", async (req, res) => {
  try {
    const email = (req.body?.email || "").toString().trim().toLowerCase();
    const token = (req.body?.token || "").toString().trim();
    if (!email || !token) return res.json({ valid: false });

    const url = `https://api.paystack.co/transaction/verify/${encodeURIComponent(token)}`;
    const r = await fetch(url, { headers: { Authorization: `Bearer ${PAYSTACK_SECRET_KEY}` } });
    const data = await r.json();

    const paid = data?.data?.status === "success";
    const paidEmail = (data?.data?.customer?.email || "").toLowerCase();
    const amount = Number(data?.data?.amount || 0); // kobo
    const currency = data?.data?.currency || "NGN";

    let amountOk = true;
    if (EXPECTED_AMOUNT_KOBO) amountOk = amount >= Number(EXPECTED_AMOUNT_KOBO);
    const emailOk = paidEmail === email;
    const currencyOk = currency === EXPECTED_CURRENCY;

    return res.json({ valid: Boolean(paid && amountOk && emailOk && currencyOk) });
  } catch (e) {
    console.error(e);
    return res.json({ valid: false });
  }
});

app.listen(PORT, () => console.log(`GO CBT VERIFY listening on :${PORT}`));
