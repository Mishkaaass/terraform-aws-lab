# Security policy

Terraform AWS Lab is a local educational project, not a production cloud
environment. Start from the current reviewed main branch and use the local
Floci workflow without real cloud credentials. The separate AWS workflow
requires explicit sandbox-account and cost safeguards.

See the detailed [security model](docs/SECURITY.md), [AWS safeguards](docs/AWS_RUNBOOK.md)
and [delivery verification](docs/DELIVERY.md). CI never deploys to real AWS.
The container policy blocks all CRITICAL and fixable HIGH findings; scanner
errors fail closed.

Report suspected vulnerabilities privately to the repository owner using
GitHub private vulnerability reporting if available. Do not publish tokens,
Terraform state, AWS credentials, private account information or raw scan
traffic. Do not test against any system without authorization.
