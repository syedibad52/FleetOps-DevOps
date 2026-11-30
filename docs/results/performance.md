# FleetOps Performance Test Results

## Test Environment

- AWS EC2: m7i-flex.large
- Kubernetes: K3s
- Load testing: Grafana k6
- Endpoint: /api/vehicles
- Duration: 4 minutes
- Peak target traffic: 60 requests/second

## Results

| Metric | Result |
|---|---|
| Total requests | 8,624 |
| Successful requests | 100% |
| HTTP failure rate | 0% |
| Average latency | 2.86 ms |
| P95 latency | 5.05 ms |
| Maximum latency | 37.26 ms |
| Dropped iterations | 0 |
| Performance thresholds | All passed |

## Autoscaling

- Minimum replicas: 2
- Maximum configured replicas: 4
- CPU utilization target: 60%
- Observed scaling: 2 to 3 to 2 replicas

## Conclusion

FleetOps successfully handled the configured internal
Kubernetes workload with zero HTTP failures.

Argo CD replica synchronization settings were corrected
after the test to prevent interference with HPA.
A repeat test is required to validate that correction.

Results represent an internal API benchmark, not
internet-facing latency or maximum system capacity.
