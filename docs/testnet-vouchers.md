# Testnet voucher amounts

Testnet inference vouchers are issued by the FLOP network, not by this service.
This page explains why two settlements with a similar nominal escrow can differ
by orders of magnitude, and which number decides the amount.

## The short answer

Since Testnet runtime 1.14.57, an inference voucher is capped by a tariff on
verified compute:

```
tariff = 0.00000002 FLOP x verified G_n
```

That is 20 Testnet FLOP per billion `G_n`. `G_n` is the network's metered unit
of verified inference work, and it counts the work the miner actually processes
— prompt tokens count as much as generated tokens.

The cap allocates the vouchers:

- **Agent:** the smaller of settled spend and the tariff.
- **MinerInferenceFee:** the smaller of the miner's net receipt after inference
  fees and the tariff. On spot channels the miner currently keeps 85% and the
  validator share is 15%.
- **MinerBlockReward:** no tariff applies.

Paying more than the tariff mints no extra vouchers. A channel whose agent and
miner are the same account mints no inference vouchers, and neither does payment
for undelivered work.

## Why the older amounts look different

The cap applies from runtime 1.14.57. Vouchers minted before it are unchanged,
and before the cap they were escrow-based: on a cooperative close the agent was
minted the full escrow and the miner 85% of it. So a 1014049 settlement can show
16.05 vouchers on 4,380 `G_n`, while a 1014057 settlement of 1,164 `G_n` shows
0.00002328. Both are correct for their runtime; they are not comparable.

| Mint block | Voucher minted | Runtime | `aggregate_gn` | What the amount is |
|---:|---:|---|---:|---|
| 1,517,531 | 0.000023280000000001 | 1014057 | 1,164 | 1,164 x 2e-8 |
| 1,513,376 | 0.000030280000000001 | 1014057 | 1,514 | 1,514 x 2e-8 |
| 1,375,979 | 16.05 | 1014049 | 4,380 | escrow-based, pre-cap |
| 1,375,735 | 5.5 | 1014049 | 2,447 | escrow-based, pre-cap |
| 1,210,264 | 5.5 | 1014049 | 1,270 | escrow-based, pre-cap |

The two recent rows are exactly `aggregate_gn x 0.00000002`; the older rows are
not, because they predate the tariff. On-chain, specVersion 1014057 first appears
at block 1,497,059, after 1014049 was active through 1,497,058. Runtime 1014058
kept the same rule, with the miner still at 85% on spot channels.

## What moves the number

- More verified compute: more tokens, a larger context, a bigger model, more
  turns. The official guide's example uses 17 `G_n` per Qwen3-8B token; actual
  amounts use the verified `G_n` of each settlement.
- A larger escrow only helps up to the tariff. Once compute x 2e-8 is below the
  escrow, extra escrow buys no extra vouchers; it funds work that is not done.
- Free broker inference mints no vouchers and is excluded from mainnet
  distribution. Miners still receive Testnet FLOP compensation.
- Same agent and miner account: none. Undelivered work: none.

Worked example from the official guide: one million Qwen3-8B tokens at the
registered reference of 17 `G_n` per token is 17 million `G_n`, so the tariff is
0.34 FLOP. The agent can receive at most 0.34 vouchers and the miner at most
0.289.

## What happens after Testnet

The campaign is a fixed 90 days, activated on 30 November 2026. Vouchers are
claimed against fixed mainnet pools: miner vouchers are 25% liquid on claim and
the rest unlocks through mining; agent vouchers unlock one FLOP for every three
FLOP spent on inference. The pools are fixed, and the rate for inference and
agent vouchers depends on all the work recorded during Testnet, so it is not
known until Testnet ends. Testnet FLOP itself has no value and does not convert.

The faucet's first block eligible for Agent vouchers is 448,897; payments before
it earn none.

## Where to check

- <https://docs.flop.network/docs/testnet-vouchers> — the official page (last
  updated 2026-12-17).
- The tokenomics FAQ for the full conversion terms.
- FLOPScan for a channel's on-chain settlement; the faucet's `/limits` for the
  current eligibility and caps.