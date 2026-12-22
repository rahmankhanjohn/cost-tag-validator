# cost-tag-validator

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)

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