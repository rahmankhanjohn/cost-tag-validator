---
name: Cloud Cost Tagging Validator
description: Validates the 5-key cost tagging taxonomy against Terraform, Helm, and YAML files before finance asks for cost per customer. Finds missing keys, invalid tenancy values, and case conflicts that silently split a monthly report. Reports the attributable share of your estate.
category: finops
tags: finops, cost-allocation, terraform, helm, yaml, tagging, validation, python
license: MIT
language: python
---

## Overview

Validates the 5-key cost tagging taxonomy (tenant_id, environment, service, cost_center, owner) against Terraform, Helm, and YAML configuration files before finance asks for cost per customer. Finds missing keys, invalid tenancy values, and case conflicts that silently split a monthly report into groups nobody can explain.

## Requirements

- Python 3.10+ (zero dependencies, standard library only)
- Access to Terraform, Helm values, or YAML configuration files on the local filesystem

## How to Run

The script uses only the Python standard library. No pip install required.

Run the CLI with a positional path argument:

```bash
python cost_tag_validator.py ./infrastructure/terraform
```

Or a specific file:

```bash
python cost_tag_validator.py ./helm/values.yaml
```

Or the current directory:

```bash
python cost_tag_validator.py
```

Use --json for machine-readable output:

```bash
python cost_tag_validator.py ./infrastructure/terraform --json
```

Use --report for one paste-ready summary line:

```bash
python cost_tag_validator.py ./infrastructure/terraform --report
```

Exit code 0 if all tagged, 1 if problems found.

## Output Example

```
Cost tag validator
==================================================================
  Path                    /home/user/infrastructure/terraform
  Tagged resources found  12
  Fully compliant         5
  Attributable            42%

  Missing or invalid keys
    main.tf          tenant_id         no tenant_id on this resource  (missing_key)
    main.tf          tenancy           no tenancy, shared resources need this to be split  (missing_key)
    outputs.tf       cost_center       no cost_center on this resource  (missing_key)

  Case conflicts (these split your reports)
    owner            Team-Payments vs team-payments
    cost_center      Eng-42 vs eng-42

  Shared resources need a split method agreed with finance,
  then written down and applied the same way every month.
```

## Report mode output

```
Cost tagging: 5 of 12 tagged resources carry the full 5-key taxonomy (42% attributable). Case conflicts on 2 keys: Team-Payments vs team-payments, Eng-42 vs eng-42. 7 resources are missing keys. Checked 2026-12-23.
```

## JSON output

```json
{
  "root": "/home/user/infrastructure/terraform",
  "resources_scanned": 12,
  "resources_fully_tagged": 5,
  "attributable_percent": 42.0,
  "problems": [
    {
      "file": "main.tf",
      "issues": [
        ["missing_key", "tenant_id", "no tenant_id on this resource"],
        ["missing_key", "tenancy", "no tenancy, shared resources need this to be split"]
      ]
    }
  ],
  "case_conflicts": [
    {
      "key": "owner",
      "variants": ["Team-Payments", "team-payments"]
    }
  ]
}
```

## What This Skill Does

1. Walks a directory tree reading Terraform (.tf), Helm values (.yaml/.yml), and YAML or JSON files
2. Extracts tag blocks: Terraform `tags = { key = "value" }`, YAML indented `tags:` blocks, and JSON `"tags": { ... }`
3. Validates each tag block against 5 required keys: tenant_id, environment, service, cost_center, owner
4. Checks the tenancy key: must be "shared" or "dedicated"
5. Validates environment values: must be prod, staging, or dev
6. Detects case conflicts in owner, cost_center, service, and tenant_id values that silently split monthly reports
7. Reports the attributable percentage: how many tagged resources carry the full taxonomy

## What This Skill Does NOT Do

- Does not generate corrected files or fixes (it diagnoses only)
- Does not report cost amounts or namespace cost breakdowns
- Does not connect to cloud provider APIs or billing systems
- Does not validate AWS resource tags or Azure resource tags directly

## Use Cases

- **FinOps cost tagging validation**: Find which resources have missing or inconsistent tags before finance asks for cost per customer
- **Pre-deployment validation**: Run before deploying Terraform changes to catch tagging errors
- **CI/CD integration**: Use --json flag with exit code to block PRs with untagged resources
- **Cost allocation auditing**: Find which resources carry untagged cost that should be billed to teams

## License

MIT License - see [LICENSE](LICENSE)

## Author

Rahman Khan | Products and Solutions at Pico Public Cloud
[LinkedIn](https://linkedin.com/in/rahmankhanjohn) | [GitHub](https://github.com/rahmankhanjohn/cost-tag-validator)