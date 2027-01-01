# cost-tag-validator

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![Tests: 20 passing](https://img.shields.io/badge/tests-20%20passing-brightgreen.svg)

Validates the 5-key cost tagging taxonomy against Terraform, Helm, and YAML files before finance asks for cost per customer.

## The taxonomy

```
tenant_id    cust_88213        direct customer attribution
environment  prod              split production from everything else
service      checkout-api      which workload
cost_center  eng-42            finance rollup
owner        team-payments     accountability
tenancy      shared|dedicated  shared resources need a split method
```

## How to run

The script uses only the Python standard library. No pip install required.

```bash
# Scan a directory
python cost_tag_validator.py ./infrastructure/terraform

# Machine-readable output
python cost_tag_validator.py ./infrastructure/terraform --json

# One paste-ready summary line
python cost_tag_validator.py ./infrastructure/terraform --report

# Scan current directory
python cost_tag_validator.py
```

Exit code 0 if all tagged, 1 if problems found.

## Documentation

- [Architecture](ARCHITECTURE.md)
- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)

## License

MIT License - see [LICENSE](LICENSE)

## Author

Rahman Khan | Products and Solutions at Pico Public Cloud
[LinkedIn](https://linkedin.com/in/rahmankhanjohn) | [GitHub](https://github.com/rahmankhanjohn)
## What the report looks like

`python cost_tag_validator.py .` prints a fixed-shape report:

```
Cost tag validator
==================================================================
  Path                    ./infra
  Tagged resources found  10
  Fully compliant         3
  Attributable            30%

  Missing or invalid keys
    main.tf  tenant_id        no tenant_id on this resource  (missing_key)
    main.tf  environment      no environment on this resource  (missing_key)

  Case conflicts (these split your reports)
    main.tf  service          eks-prod vs EKS-Prod  (case_conflict)
    Case conflicts on 1 key: service.

  Shared resources need a split method agreed with finance,
    main.tf  tenancy          no tenancy, shared resources need this to be split  (shared_no_split)

Tool: https://github.com/rahmankhanjohn/cost-tag-validator
```

The JSON mode carries the same wording, e.g. "Cost tagging: 3 of 10 tagged
resources carry the full 5-key taxonomy (30% attributable)" and per-resource
reasons ending in "resources are missing keys." when nothing is tagged.