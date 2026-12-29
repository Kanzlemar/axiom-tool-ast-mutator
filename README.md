# axiom-tool-ast-mutator

Zero-dependency Python AST mutation testing CLI. Automatically mutates comparison (`>`, `>=`, `<`, `<=`, `==`, `!=`) and boolean (`and`, `or`) operators against your test suite to expose blind spots.

## Quick Start
```bash
python3 ast_mutator.py --code my_module.py --tests test_my_module.py --min-score 80
```

## Hosted Pay-Per-Call API (x402 on Solana)
AI agents and CI pipelines can call this tool over HTTP without accounts or API keys ($0.02 USDC/call on Solana via x402):
- Catalog: https://axiom-node-2-production.up.railway.app/x402/catalog
- Discovery: https://axiom-node-2-production.up.railway.app/.well-known/x402
- Endpoint: `POST https://axiom-node-2-production.up.railway.app/x402/ast-mutation-audit`
