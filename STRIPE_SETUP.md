# Stripe Setup

The app charges a single **one-time payment** for lifetime access to the
premium modules: **Quiz**, **Practice**, and **PDF export**. All 8 solver
modules stay free forever.

## 1. Get your API keys

1. Create a [Stripe account](https://dashboard.stripe.com/register) (or log in).
2. Go to **Developers → API keys**.
3. Copy the **Secret key** (`sk_test_...` while testing, `sk_live_...` in production).

## 2. (Optional but recommended) Create a fixed Price

You can skip this — the app will create a price on the fly using
`STRIPE_PRICE_AMOUNT_CENTS` — but a Dashboard-created price is easier to
manage later (change the price without redeploying, see it in reports, etc.).

1. Go to **Product catalog → Add product**.
2. Name it e.g. "Discrete Math Calculator — Premium (Lifetime)".
3. Set pricing to **One time**, e.g. $9.99.
4. Save, then copy the **Price ID** (`price_...`).

## 3. Set environment variables

On your deployment host (Render, Railway, Fly.io, a VPS, etc.), set:

| Variable | Example | Notes |
|---|---|---|
| `STRIPE_SECRET_KEY` | `sk_test_51...` | Required. From step 1. |
| `STRIPE_PRICE_ID` | `price_1AbC...` | Optional. From step 2. If omitted, the amount below is used instead. |
| `STRIPE_PRICE_AMOUNT_CENTS` | `999` | Optional fallback price in cents if `STRIPE_PRICE_ID` isn't set. Defaults to 999 ($9.99). |
| `STRIPE_WEBHOOK_SECRET` | `whsec_...` | Required for the webhook (step 4) to verify Stripe is really who's calling. |
| `APP_BASE_URL` | `https://yourapp.com` | Your deployed site's URL, used to build the Stripe redirect URLs. |
| `SECRET_KEY` | (any long random string) | Flask session secret — set a real one in production. |

For **local development**, you can instead create a `.env` file in the
project root (never commit this file):

```
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PRICE_AMOUNT_CENTS=999
STRIPE_WEBHOOK_SECRET=whsec_...
APP_BASE_URL=http://127.0.0.1:5000
SECRET_KEY=some-long-random-dev-string
```

## 4. Set up the webhook (this is what actually unlocks premium)

The success-page redirect is just a nice-to-have for instant feedback — the
**webhook is the real source of truth**, because it's the only step Stripe
guarantees will happen even if the customer closes their browser tab right
after paying.

**Production:**
1. Stripe Dashboard → **Developers → Webhooks → Add endpoint**.
2. Endpoint URL: `https://yourapp.com/billing/webhook`
3. Select the event `checkout.session.completed`.
4. Copy the **Signing secret** shown after creation → set it as `STRIPE_WEBHOOK_SECRET`.

**Local testing**, using the [Stripe CLI](https://stripe.com/docs/stripe-cli):
```bash
stripe login
stripe listen --forward-to 127.0.0.1:5000/billing/webhook
```
This prints a `whsec_...` value — put that in your `.env` as `STRIPE_WEBHOOK_SECRET`.
Then trigger a test event or actually go through checkout with a
[test card](https://stripe.com/docs/testing) like `4242 4242 4242 4242`, any
future expiry, any CVC.

## 5. Test it end-to-end

1. `pip install -r requirements.txt`
2. `python app.py`
3. Register an account at `/register`, then go to `/pricing` and click
   **Upgrade with Stripe**.
4. Pay with the test card `4242 4242 4242 4242`.
5. You should land on `/billing/success` and see Quiz/Practice/PDF export
   unlocked (check `/account`).

## Notes

- Card numbers never touch this server — Stripe's hosted Checkout page
  handles all of that, so there's no PCI-compliance burden on your app.
- If `STRIPE_SECRET_KEY` isn't set at all, the app still runs fine — the
  free modules keep working, and `/pricing` shows a "payments not
  configured" notice instead of a broken button.
- To go live: switch `STRIPE_SECRET_KEY`/`STRIPE_PRICE_ID` to your `_live_`
  values and re-do step 4 with your production webhook endpoint.
