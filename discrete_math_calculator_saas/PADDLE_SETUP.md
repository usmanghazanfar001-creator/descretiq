# Paddle Setup (works from Pakistan)

Stripe doesn't support Pakistani sellers directly, and Lemon Squeezy's
payouts route through Stripe Connect internally — which also excludes
Pakistan. **Paddle pays out directly to Pakistan**, so it's the payment
method this app uses for you.

Paddle is a **Merchant of Record**: Paddle is the legal seller on every
receipt, and Paddle collects/remits sales tax and VAT worldwide for you.
You don't need a US or UK company to use it.

This app sells **three recurring subscription prices**:

| Plan | Price | Billing |
|---|---|---|
| Student | $4.99 | Monthly |
| Annual | $39.99 | Yearly (same access as Student) |
| Pro AI | $7.99 | Monthly |

## 1. Create a Paddle account

1. Sign up at [paddle.com](https://www.paddle.com) (or use the free
   [Sandbox](https://sandbox-login.paddle.com/signup) first to test —
   recommended, since it costs nothing and behaves identically).
2. Complete the seller onboarding (business details, payout method —
   Paddle typically pays out via bank transfer or Payoneer).

## 2. Create three Prices

Paddle Dashboard → **Catalog → Products**. Create one product per plan
(or one product with three prices — either works), each with a
**Recurring** price:

1. **Student Monthly** — $4.99, billed monthly.
2. **Student Annual** — $39.99, billed yearly.
3. **Pro AI Monthly** — $7.99, billed monthly.

Copy each **Price ID** (`pri_01h...`).

## 3. Get your API credentials

Paddle Dashboard → **Developer Tools → Authentication**:

| Variable | Where to find it | Secret? |
|---|---|---|
| `PADDLE_API_KEY` | "API keys" — used server-side to verify payments/subscriptions | **Yes — keep secret** |
| `PADDLE_CLIENT_TOKEN` | "Client-side tokens" — used in the browser to open checkout | No, safe to expose |

## 4. Set up the webhook (this is what actually keeps access in sync)

1. Paddle Dashboard → **Developer Tools → Notifications → New destination**.
2. URL: `https://yourapp.com/billing/paddle/webhook`
3. Subscribe to these events:
   - `subscription.created`
   - `subscription.updated`
   - `subscription.canceled`
   - `subscription.paused`
   - `subscription.resumed`
   - `transaction.completed`
4. Copy the **signing secret** → set as `PADDLE_WEBHOOK_SECRET`.

The webhook is authoritative — it's what actually keeps `users.plan` in
sync with reality (renewals, cancellations, failed payments, plan
switches). The in-browser confirmation (`/billing/paddle/confirm`) is only
for instant feedback right after checkout, and it independently
re-verifies against Paddle's API before trusting anything the browser says.

## 5. Set environment variables

```
PADDLE_ENV=sandbox
PADDLE_API_KEY=pdl_sdbx_apikey_...
PADDLE_CLIENT_TOKEN=test_...
PADDLE_WEBHOOK_SECRET=ntfset_...
PADDLE_STUDENT_MONTHLY_PRICE_ID=pri_01h...
PADDLE_STUDENT_ANNUAL_PRICE_ID=pri_01h...
PADDLE_PRO_AI_MONTHLY_PRICE_ID=pri_01h...
APP_BASE_URL=http://127.0.0.1:5000
SECRET_KEY=some-long-random-dev-string
FREE_DAILY_CALCULATION_LIMIT=15
PRO_AI_DAILY_REQUEST_LIMIT=50
```

Locally, put these in a `.env` file in the project root (never commit it).
On your host (Render, Railway, a VPS, etc.), set them as real environment
variables.

## 6. Test it end-to-end (Sandbox)

1. `pip install -r requirements.txt`
2. `python app.py`
3. Register an account, go to `/pricing`, click **Choose Student** (or any plan).
4. Pay with a [Paddle sandbox test card](https://developer.paddle.com/concepts/payment-methods/test-cards),
   e.g. `4242 4242 4242 4242`, any future expiry, any CVC.
5. You should land on `/billing/success`; check `/account` — it should show
   your plan, renewal date, and (for Free users only) daily usage.
6. Test the full lifecycle in the Paddle Dashboard: cancel the subscription
   there and confirm `/account` reflects it after the webhook fires (may
   take a few seconds).

For local webhook testing, Paddle needs a public URL — use a tunnel like
[ngrok](https://ngrok.com) (`ngrok http 5000`) and point the webhook at
the ngrok URL instead of `127.0.0.1`.

## 7. Go live

Once sandbox testing works:
1. Switch to your **live** Paddle account (top-left switcher in the
   Dashboard) and redo steps 2–4 there.
2. Update `PADDLE_ENV=production` and swap in the live API key, client
   token, the three live price ids, and webhook secret.
3. Redo the webhook setup pointing at your production URL.

## Notes

- **Free tier limit**: `FREE_DAILY_CALCULATION_LIMIT` (default 15) applies
  only to *logged-in* Free-plan users — anonymous/guest visitors currently
  aren't capped since there's no account to track usage against. If you
  want guests capped too, that needs IP- or cookie-based tracking, which
  isn't implemented yet.
- **Plan hierarchy**: Free (0) < Student/Annual (1) < Pro AI (2). Anything
  gated with `@requires_plan("student")` also passes for Pro AI users.
- Both Paddle and the earlier one-time-payment Stripe integration exist in
  this codebase side by side for backward compatibility with anyone who
  already paid the old way — they still get Student-level access forever.
- Card numbers never touch this server in either flow.

