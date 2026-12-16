# Go-to-Market Strategy

## Beachhead

Start with teams that already spend money on EVM bytecode efficiency:

- Ethereum L2/rollup teams with high-volume routers and bridges;
- DeFi protocols where gas affects liquidation and arbitrage behavior;
- MEV/search infrastructure and wallet relayers;
- smart-contract audit firms that want a verifiable optimization add-on.

The initial offer is a **free public GasGolf audit**: upload baseline bytecode and five representative calls, receive a reproducible gas-savings report with attestations. This creates a benchmark and a sales conversation without asking for procurement budget first.

## Funnel

1. **Open benchmark report** — free, shareable, links to a task page and judge-readable attestation.
2. **Paid bounty pool** — customer funds a task; miners compete; top three split 60/25/15.
3. **Managed private task room** — customer keeps calldata private; pays subscription plus bounty fee.
4. **Enterprise integration** — CI check that runs the GasGolf evaluator on every contract build and opens optimization tasks automatically.

## Distribution channels

- Bittensor ecosystem: validator outreach, subnet directory listings, HackQuest submission community.
- Ethereum developer communities: rollup developer forums, audit firm partnerships, open-source optimizer grants.
- Content: publish before/after bytecode case studies with reproducible gas numbers and links to runnable tasks.

## First 90 days after hackathon

| Window | Goal | Metric |
| --- | --- | --- |
| Days 1–14 | Public launch on testnet; 10 seed tasks across common Solidity patterns | 10 tasks, 3 independent miners |
| Days 15–30 | First paid pilot with one audit firm or L2 team | 1 paid pool, ≥ 3 valid submissions |
| Days 31–60 | Add repeatable benchmark categories and public dashboard | 50 solved tasks, 5 active miners |
| Days 61–90 | Launch private task rooms and enterprise CI report | 3 paying customers / LOIs |

## Pricing

- Public tasks: bounty pool funded by customer; 2% protocol fee to treasury.
- Private task room: monthly subscription plus same bounty fee.
- CI integration: tiered by evaluation volume; free for open-source repositories.

## Moats

- Replayable attestation corpus and benchmark history.
- Miner competition and optimizer reputation.
- Distribution through Bittensor validators and Ethereum audit/rollup partners.
- Network effects: more tasks attract better miners, better miners attract more paid tasks.