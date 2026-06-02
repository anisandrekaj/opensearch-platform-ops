# JVM Tuning Guide for OpenSearch / Elasticsearch

## Heap Size

The single most impactful JVM setting.

### Rules

1. Set heap to **50% of available node RAM**
2. **Never exceed 26–30 GB** — above this, the JVM cannot use compressed ordinary object pointers (compressed OOPs), causing a sharp increase in memory usage for object references
3. Use the same value for `-Xms` and `-Xmx` to prevent heap resizing pauses

### Examples

| Node RAM | Recommended heap |
|----------|-----------------|
| 8 GB | 4 GB |
| 16 GB | 8 GB |
| 32 GB | 16 GB |
| 64 GB | 26 GB (cap here) |
| 128 GB | 26 GB heap + large OS file cache |

### Configuring heap (OpenSearch)

```bash
# /etc/opensearch/jvm.options
-Xms16g
-Xmx16g
```

For containerised deployments (Kubernetes), set via environment variable:

```yaml
env:
  - name: OPENSEARCH_JAVA_OPTS
    value: "-Xms16g -Xmx16g"
```

## Garbage Collector

Use **G1GC** for heaps > 6 GB (default in modern JDK).

```bash
# jvm.options
-XX:+UseG1GC
-XX:G1ReservePercent=25
-XX:InitiatingHeapOccupancyPercent=30
```

## Monitoring JVM Health

### Key metrics (Prometheus / OpenSearch API)

```bash
# Via OpenSearch API
GET _nodes/stats/jvm

# Watch heap pressure
GET _cat/nodes?v&h=name,heap.percent,heap.current,heap.max,ram.percent
```

### Alert thresholds

| Metric | Warning | Critical |
|--------|---------|----------|
| Heap used % | 75% | 85% |
| GC time (old gen) | > 5% of time | > 15% of time |
| JVM uptime reset | — | Restart detected |

## Diagnosing GC Pressure

Enable GC logging to diagnose long pauses:

```bash
-Xlog:gc*:file=/var/log/opensearch/gc.log:time,uptime:filecount=5,filesize=20m
```

Parse with `gc-log-analyzer` or forward to your log platform for analysis.

## Common Issues

**High heap usage after write surge**
- Cause: Indexing buffer not flushed, large in-flight segments
- Fix: Trigger `POST index/_flush`, check `indices.memory.index_buffer_size`

**Frequent full GC pauses**
- Cause: Heap too small for query/agg workload or large field data cache
- Fix: Increase heap (up to 26 GB cap), enable field data circuit breaker

**OutOfMemoryError: GC overhead limit exceeded**
- Cause: Heap exhausted, GC consuming > 98% of CPU
- Fix: Immediate restart, then increase heap or reduce shard count
