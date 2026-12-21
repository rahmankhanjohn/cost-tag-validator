---
name: Cloud Cost Tagging Validator
description: Validates cost tagging taxonomy against Terraform, Helm, and YAML files before finance asks for cost per customer. Finds missing keys, invalid tenancy values, and case conflicts that silently split a monthly report into groups nobody can explain. Reports the attributable share per namespace.
category: finops
tags: cost-tags, tags, terraform, helm, yaml, finops, cost-allocation, validation
license: MIT
language: python
price: 29

## Overview

Cost Tag Validator reads Terraform (.tf), Helm values (.yaml/.yml), and raw YAML configuration files to validate cost tagging taxonomies. It finds missing namespace tags, invalid weight values, case conflicts in namespace names (e.g., "team-alpha" vs "team-Alpha"), and other issues that silently split a monthly cost report into groups nobody can explain.

## Requirements

- Python 3.10+
- Access to Terraform (.tf), Helm values (.yaml/.yml), or YAML configuration files on the local filesystem

## How to Run

This plugin reads Terraform, Helm values, and YAML configuration files to validate cost tagging taxonomies.

Run the CLI:

```bash
python cost-tag-validator.py --path ./infrastructure/terraform
```

Or:

```bash
python cost-tag-validator.py --path ./helm/values.yaml
```

## Output Example

```
Namespace: team-alpha | TotalCost: 300.00 | UntaggedCost: 45.00 | TaggedCost: 255.00
Namespace: team-beta | TotalCost: 200.00 | UntaggedCost: 200.00 | TaggedCost: 0.00
Namespace: team-gamma | TotalCost: 100.00 | UntaggedCost: 0.00 | TaggedCost: 100.00
```

## What This Skill Does

1. Scans Terraform (.tf), Helm values (.yaml/.yml), and raw YAML configuration files
2. Identifies namespace keys and their associated cost values
3. Detects missing tags/namespaces that should have cost attribution
4. Finds invalid weight values (e.g., negative or zero weights that should carry no share)
5. Detects case conflicts in namespace names (e.g., "team-alpha" vs "team-Alpha") that cause silent double-counting
6. Reports the attributable share of cost per namespace
7. Outputs cost per namespace with untagged/tagged breakdown

## Use Cases

- **FinOps cost attribution**: Find which namespaces have untagged costs that finance can't attribute
- **Pre-deployment validation**: Run before deploying Terraform changes to catch tagging errors
- **Cost allocation auditing**: Find which namespaces are carrying untagged costs
- **Multi-cloud cost attribution**: Find what would break if infrastructure moved to another cloud

## Example Output

```
Namespace: team-alpha | TotalCost: 300.00 | UntaggedCost: 45.00 | TaggedCost: 255.00
Namespace: team-beta | TotalCost: 200.00 | UntaggedCost: 200.00 | TaggedCost: 0.00
Namespace: team-gamma | TotalCost: 100.00 | UntaggedCost: 0.00 | TaggedCost: 100.00
```

## License

MIT License - see [LICENSE](LICENSE)

## Author

Rahman Khan | Products and Solutions at Pico Public Cloud
[LinkedIn](https://linkedin.com/in/rahmankhanjohn) | [GitHub](https://github.com/rahmankhanjohn/cost-tag-validator)