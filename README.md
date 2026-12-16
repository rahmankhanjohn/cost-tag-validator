# cost-tag-validator

![Tests](https://github.com/rahmankhanjohn/cost-tag-validator/actions/workflows/test.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
[![XERJ Corpus Hub contributor](https://hub.xerj.org/contributors/rahmankhanjohn/badge.svg)](https://hub.xerj.org/contributors/rahmankhanjohn)
![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)
![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)
![Tests: 20](https://img.shields.io/badge/tests-20%20passing-brightgreen.svg)
![GitHub stars](https://img.shields.io/github/stars/rahmankhanjohn/cost-tag-validator?style=social)
![Last commit](https://img.shields.io/github/last-commit/rahmankhanjohn/cost-tag-validator)

Check the tagging taxonomy before finance asks you for cost per customer.

A cloud bill tells you what you spent. It does not tell you which customer spent it. That number comes from tags, and tags fail quietly: a key missing here, a value with different capitalisation there, and the monthly report splits into groups nobody can explain.

This tool reads Terraform, Helm and YAML files and checks every tagged resource against the taxonomy.

## The taxonomy

| Key | Example | Why |
|-----|---------|-----|
| `tenant_id` | `cust_88213` | direct customer attribution |
| `environment` | `prod` | split production from everything else |
| `service` | `checkout-api` | which workload |
| `cost_center` | `eng-42` | finance rollup |
| `owner` | `team-payments` | accountability |
| `tenancy` | `shared` or `dedicated` | the pivot: dedicated attributes directly, shared needs a split method |

Five keys are mandatory. `tenancy` decides whether the resource attributes directly or lands in the shared bucket, so the tool flags it when it is missing.

## Recognition

Indexed on the [XERJ Corpus Hub](https://hub.xerj.org/contributors/rahmankhanjohn) - the open reference memory AI coding agents search before they write code.

## Requirements

Python 3.9+, no dependencies.

## Usage

```
python3 cost_tag_validator.py ./infra
python3 cost_tag_validator.py . --report
```

```
Cost tag validator
==================================================================
  Path                    /home/you/infra
  Tagged resources found  24
  Fully compliant         20
  Attributable            83%

  Missing or invalid keys
    helm/app/values.yaml  environment      environment is not a known environment  (unknown_environment)
    terraform/main.tf  owner            no owner on this resource  (missing_key)
    terraform/main.tf  owner            no owner on this resource  (missing_key)
    terraform/main.tf  tenancy          no tenancy, shared resources need this to be split  (missing_key)
    terraform/main.tf  tenancy          tenancy must be shared or dedicated  (bad_tenancy)

  Case conflicts (these split your reports)
    owner        Team-Payments vs team-payments

  Shared resources need a split method agreed with finance,
  then written down and applied the same way every month.
```

That is a real run over a 24-resource Terraform, Helm and YAML tree. The path
is the only line that changes from machine to machine.

Case conflicts are the quiet failure. `Team=Payments` and `Team=payments` are two different values to every cloud cost explorer, which is why a chart shows three groups when you expected one.

Exit code 0 when everything passes, 1 when there are problems, 2 when the path does not exist or is not a directory.

## Report mode

`--report` prints one line for a runbook or a status report:

```
Cost tagging: 20 of 24 tagged resources carry the full 5-key taxonomy (83% attributable). Case conflicts on 1 key: Team-Payments vs team-payments. 4 resources are missing keys. Checked 2026-12-16. Tool: https://github.com/rahmankhanjohn/cost-tag-validator
```

## Tests

```
python3 -m unittest test_cost_tag_validator -v
```

## Where this comes from

Written while preparing *Cost Per Customer: The Number Your Bill Never Shows*, built on the FinOps field guide data on multi-tenant cost attribution.

## License

MIT

## Who is this for?

No telemetry in this tool. If you use it, plan to, or rejected it, tell us your environment in [the discussion thread](https://github.com/rahmankhanjohn/cost-tag-validator/discussions/1). Operator replies steer the roadmap.
