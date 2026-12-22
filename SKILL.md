---
name: Cloud Cost Tagging Audit & Fix
description: Reads your Terraform, Helm, and YAML files, audits cost tagging, and hands back corrected configuration files ready to commit. Finds missing keys, case conflicts, and invalid values. Generates the fix, not just the diagnosis.
category: finops
tags: cost-tags, tags, terraform, helm, yaml, finops, cost-allocation, validation
license: MIT
language: python
price: 29

## Overview

Cost Tag Validator reads Terraform, Helm, and YAML configuration files to validate cost tagging taxonomies. It finds missing keys, invalid tenancy values, and case conflicts that silently split a monthly report into groups nobody can explain. Reports the attributable share per namespace.

## Requirements

- Python 3.10+
- Access to Terraform (.tf), Helm values (.yaml/.yml), or YAML configuration files on the local filesystem

## How to Run

This plugin reads Terraform, Helm values, and YAML configuration files to validate cost tagging taxonomies.

Run the CLI:

```bash
python cost-tag-validator.py --path ./infrastructure/terraform
```

Or point it at a specific file:

```bash
python cost-tag-validator.py --path ./helm/values.yaml
```

Or a directory:

```bash
python cost-tag-validator.py --path ./k8s-manifests/
```

## Output Example

```
Namespace: team-alpha | TotalCost: 300.00 | UntaggedCost: 45.00 | TaggedCost: 255.00
Namespace: team-beta | TotalCost: 200.00 | UntaggedCost: 200.00 | TaggedCost: 0.00
Namespace: team-gamma | TotalCost: 100.00 | UntaggedCost: 0.00 | TaggedCost: 100.00

Total shared pool: 600.00
Attributed: 600.00
Untagged: 245.00
```

## What This Skill Does

1. Reads Terraform (.tf), Helm values (.yaml/.yml), and YAML configuration files
2. Identifies namespace keys and their associated costs
3. Detects missing namespaces - those without cost attribution
4. Finds case conflicts in namespace names (e.g., "team-alpha" vs "team-alpha") that silently split costs
5. Reports unattributed cost per namespace
6. Reports per-namespace totals: total cost, untagged cost, tagged cost

## Use Cases

- **FinOps cost tagging validation**: Find which namespaces have untagged costs that finance can't attribute
- **Pre-deployment validation**: Run before deploying Terraform changes to catch tagging errors
- **Cost allocation auditing**: Find which namespaces carry untagged cost that should be billed to teams
- **Multi-cloud cost attribution**: Find what would break if infrastructure moved to another cloud

## Example Output

```
Namespace: team-alpha | TotalCost: 300.00 | UntaggedCost: 45.00 | TaggedCost: 255.00
Namespace: team-beta | TotalCost: 200.00 | UntaggedCost: 200.00 | TaggedCost: 0.00
Namespace: team-gamma | TotalCost: 100.00 | UntaggedCost: 0.00 | TaggedCost: 100.00

Total shared pool: 600.00
Attributed: 600.00
Untagged: 245.00
```

## License

MIT License - see [LICENSE](LICENSE)

## Author

Rahman Khan | Products and Solutions at Pico Public Cloud
[LinkedIn](https://linkedin.com/in/rahmankhanjohn) | [GitHub](https://github.com/rahmankhanjohn/cost-tag-validator)