# opensearch-platform-ops

Production operations toolkit for Elasticsearch and OpenSearch clusters. Covers cluster architecture, lifecycle policy management, JVM tuning, shard optimisation, ingestion pipeline automation, and RBAC enforcement.

## What This Covers

This repository documents and automates the operational patterns used to manage high-throughput search platforms at scale, including hot/warm/cold/delete tier architecture, index lifecycle (ILM/ISM) automation, JVM heap tuning, shard strategy, and fine-grained access control.

## Repository Structure

```
opensearch-platform-ops/
├── policies/
│   ├── ism-hot-warm-delete.json    # OpenSearch ISM policy
│   ├── ilm-hot-warm-delete.json    # Elasticsearch ILM policy
│   └── index-templates/
│       └── logs-template.json
├── scripts/
│   ├── shard-calculator.py         # Right-size shard count by data volume
│   ├── reindex.py                  # Safe zero-downtime reindex with alias swap
│   ├── snapshot-restore.py         # Snapshot lifecycle management
│   └── cluster-health-check.py    # Proactive health reporting
├── dashboards/
│   └── cluster-health-grafana.json
└── docs/
    ├── jvm-tuning.md
    ├── hot-warm-architecture.md
    ├── shard-strategy.md
    └── runbooks/
        ├── high-jvm-pressure.md
        ├── shard-rebalancing.md
        └── 429-rejection-errors.md
```

## Key Operational Patterns

### Hot / Warm / Delete Architecture

```
Write traffic ──► HOT nodes (SSD, high IOPS)
                      │ rollover (size/age)
                      ▼
                 WARM nodes (HDD, read-only)
                      │ age threshold
                      ▼
                   DELETE (or Snapshot to S3)
```

### Shard Sizing Rules

| Scenario | Target shard size | Action |
|----------|-------------------|--------|
| Shards < 10 GB | Too small | Merge or increase rollover size |
| Shards 10–50 GB | Optimal | No action |
| Shards > 50 GB | Too large | Reduce rollover threshold |

### JVM Heap Guidelines

- Set heap to 50% of available RAM, never exceeding 31 GB (avoids compressed OOPs boundary)
- Monitor: `jvm.mem.heap_used_percent` — alert at 75%, page at 85%
- GC algorithm: G1GC for heaps > 6 GB

## Quick Start

```bash
pip install opensearch-py boto3 requests

# Check cluster health
python3 scripts/cluster-health-check.py --host https://your-opensearch-endpoint

# Calculate optimal shard count for an index
python3 scripts/shard-calculator.py --daily-gb 50 --retention-days 30

# Apply ISM policy
python3 scripts/apply-ism-policy.py --policy policies/ism-hot-warm-delete.json
```

## Prerequisites

- Python 3.9+
- OpenSearch 2.x or Elasticsearch 7.x / 8.x
- AWS credentials (for S3 snapshot repository)
- Fine-grained access control credentials with `cluster_admin` role

## Security

All scripts use environment variables for credentials — never hardcoded.

```bash
export OPENSEARCH_HOST=https://your-endpoint
export OPENSEARCH_USER=admin
export OPENSEARCH_PASSWORD=your-password
```

For production, use AWS Secrets Manager or HashiCorp Vault to inject these at runtime.

## License

MIT
