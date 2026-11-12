# South African crypto/ZAR premium — measured 2026-11-12

Question from the owner: "is there a flow that creates income from price fluctuations, e.g. a $1 stablecoin
where the market drops but ZAR exchanges are higher, so you get a better return?"

## Live measurements (VERIFIED this session, commands below)

```
USD/ZAR spot                16.5874   (open.er-api.com/v6/latest/USD, updated 2026-11-12T00:02:31Z)
Binance BTC/USDT           $73,282.01
  -> implied ZAR price      R1,215,560.06   (73,282.01 x 16.5874)
Luno XBTZAR bid             R1,228,101.00
  SA premium on selling      +1.03% gross
Luno XBTZAR ask             R1,229,439.00   (+1.14%)
Luno ask/bid spread BTC      0.11%
Binance USDT/ZAR             16.7504  -> premium over spot +0.98%
Luno  USDTZAR bid/ask        16.7553 / 16.7554 (spread 0.001%)
```

Commands:
- `curl -s https://open.er-api.com/v6/latest/USD`
- `curl -s "https://api.binance.com/api/v3/ticker/price?symbols=[\"BTCUSDT\",\"ETHUSDT\",\"USDTZAR\"]"`
- `curl -s https://api.mybitx.com/api/1/tickers` (Luno public API; api.luno.com works identically)
- VALR's public summary endpoint returned 404 (INCONCLUSIVE, not absent) - no VALR data.

**So the phenomenon is real and it is not small:** crypto prices ~1% higher in ZAR than the FX-implied rate.
This is the well-known SA capital-controls premium. It exists structurally, not randomly, and "market goes
down" is irrelevant to it - the premium is the tradable quantity, not the price direction.

## The economics (this is where it stops being a flow)

Break-even needs gross premium > total cost. Measured gross premium is 1.03%:

| variant | cost | net |
|---|---|---|
| Fiat legs only, 1% venue fee | 1.00% | +0.03% |
| 1% venue fee + BTC transfer | 1.05% | -0.02% |
| **Full round trip (buy intl -> sell SA -> convert ZAR back to USD)** | **3.55%** (1.00% fee + 0.05% transfer + ~2.5% bank FX spread) | **-2.52%** |

`curl https://guide.luno.com/hc/en-gb/articles/11035643143325` returns a **Cloudflare interstitial**,
so Luno's exact maker/taker fee is INCONCLUSIVE this session - the 1% figure is the widely used
approximation and **must be verified in-app before relying on it**.

Capital required at 1% net: R500/month needs R50,000 turnover; R2,000/month needs R200,000;
R10,000/month needs R1,000,000.

## Verdict

1. **The premium is real** (+~1% on BTC and on stablecoins, both measured the same minute).
2. **The full round trip is a loss** (-2.5%), because the ZAR->USD conversion costs more than the
   premium. Closing the loop is what kills it.
3. **Only the one-way direction works**: hold USD/stablecoin offshore, sell into ZAR locally at the
   premium, and spend/keep the ZAR. No conversion back = no FX spread = the ~1% is yours. To make
   R2,000/month you need R200,000 of monthly turnover at that rate.
4. **The risks that remain even one-way:** OTC counterparty fraud (fake EFT/reference numbers are the
   standard loss in SA crypto P2P), venue fees, and exchange control - SARB approval governs moving
   money across the border, and an offshore->local crypto sale is not a legal LAO channel for large sums.
5. **MiniPay cannot be the venue for this**: their ToS states Blueboard "does not facilitate or provide
   fiat to crypto exchange, crypto to fiat exchange, or crypto to crypto exchange services", and using
   the wallet as a business is a ToS risk on top of the fraud risk. Luno is an exchange but has its own
   limits, KYC tiers and withdrawal rules.

## Honest framing for the owner
"Market goes down so ZAR is higher" is a misunderstanding of the mechanism: the SA premium is roughly
independent of direction, it is ~1%, and it is already competed for by every OTC desk in the country.
It is a real but small, one-way-only edge that needs meaningful capital and a trustworthy counterparty -
not a compounding "play on each other". Anything that compounds is not arbitrage; it is speculation or
lending, and both carry risk that dwarfs 1%.
