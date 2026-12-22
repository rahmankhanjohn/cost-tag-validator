# Architecture: cost-tag-validator

## Overview

A standalone Python CLI tool that reads Terraform, Helm, and YAML configuration files from a local filesystem and validates cost tagging taxonomy. Zero dependencies, zero network access required.

## System Diagram

```mermaid
graph LR
    A[Local files: .tf .yaml .yml .json] --> B[File walker]
    B --> C[Tag block extractor]
    C --> D[Taxonomy validator]
    D --> E[Case conflict detector]
    D --> F[Attributable calculator]
    E --> G[Output: text / JSON / report]
    F --> G
```

## Components

| Component | Technology | Purpose |
|-----------|------------|---------|
| File walker | os.walk (stdlib) | Walks directory tree, skips .git/.terraform/node_modules |
| Tag block extractor | re (stdlib regex) | Extracts Terraform tags = {...}, YAML tags: blocks, JSON "tags": {...} |
| Taxonomy validator | Pure Python | Validates 5 required keys + tenancy against extracted blocks |
| Case conflict detector | dict-based | Detects same key with different casing across files |
| Output formatter | argparse + json | Three modes: default text, --json, --report |

## Data Flow

1. Walk directory tree from the positional PATH argument
2. Read each file as UTF-8 text (ignore errors)
3. Extract tag blocks using regex patterns for Terraform, YAML, and JSON formats
4. Validate each block against the 5-key taxonomy: tenant_id, environment, service, cost_center, owner
5. Check tenancy key: must be "shared" or "dedicated"
6. Detect case conflicts across owner, cost_center, service, tenant_id values
7. Compute attributable percentage: fully_tagged / total_resources * 100
8. Output in the selected format (text, JSON, or one-line report)

## Design Decisions

- **Zero dependencies**: Uses only the Python standard library. No pip install required.
- **Read-only**: Does not modify any files. Diagnoses only.
- **Offline**: Does not connect to cloud provider APIs or billing systems.
- **Regex-based extraction**: Handles Terraform HCL, YAML, and JSON tag blocks without external parsers.
- **Case normalisation**: Compares lowercased values to detect conflicts while preserving original casing in output.

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All tagged resources carry the full 5-key taxonomy |
| 1 | Problems found (missing keys, case conflicts, invalid values) |
| 2 | Path not found or not a directory |