---
paths:
  - "infra/**"
---

# Infrastructure rules (Terraform / AWS)

- Everything in AWS is created by Terraform. No click-ops except one-time account setup (root MFA, budget alert if bootstrapping, Bedrock model access).
- Remote state in a private, encrypted, versioned S3 bucket with state locking. State is never committed.
- `var.enabled` turns schedules on or off. Already-scheduled one-off publish schedules are handled separately.
- Cost guardrails: no NAT gateways, load balancers, always-on EC2/ECS, or provisioned concurrency. Lambda outside a VPC unless a requirement forces it. DynamoDB on-demand (or minimal provisioned). S3 lifecycle rules expire temporary media.
- AWS Budgets alert at USD 20/month exists from day one. Alerts do not cap spend; review the bill after each phase.
- IAM: one least-privilege role per function; scope to specific ARNs. Step Functions role can invoke only its own Lambdas and activities.
- S3: Block Public Access, SSE encryption, `aws:SecureTransport` deny policy, lifecycle expiry for `tmp/` and preview media.
- CloudWatch log groups have a retention period (e.g. 14-30 days); no infinite retention.
- Tag every resource: `project = reel-forge-pipeline`, `env`.
- Never run `terraform apply` or `destroy` without the user's explicit go-ahead for that run. Always show the plan first.
