# zkperf-action

GitHub Action that audits Python functions with Monster hash orbifold coordinates and risk scoring.

## Usage

```yaml
- uses: meta-introspector/zkperf-action@v1
  with:
    path: '.'
```

## What it does

1. Walks all `.py` files in your repo
2. Hashes every function to a Monster Group orbifold coordinate (mod 71 × 59 × 47)
3. Scores risk: loop depth, call count, dangerous patterns
4. Uploads `zkperf-shards.json` as artifact

## Outputs

| Output | Description |
|--------|-------------|
| `functions` | Total functions audited |
| `high-risk` | High risk function count |
| `shards` | Path to shards.json artifact |

## Example workflow

```yaml
name: zkPerf Audit
on: [push, pull_request]
jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: meta-introspector/zkperf-action@v1
        id: zkperf
      - run: echo "${{ steps.zkperf.outputs.functions }} functions, ${{ steps.zkperf.outputs.high-risk }} high risk"
```

## Submit findings

Run locally, collect witnesses, post to https://solana.solfunmeme.com/pastebin/

## License

MIT
