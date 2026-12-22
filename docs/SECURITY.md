# Security model — local training and guarded real-AWS separation

This is an educational IaC and local AWS API lab, **not** a production-certified network or a cloud penetration test.

| Guard | What the code and tests check | What remains unproven |
| --- | --- | --- |
| Separate Terraform roots | Floci provider has explicit localhost EC2/IAM/STS endpoints and fake credentials; AWS root has `allowed_account_ids` | Manual commands outside these workflows |
| Guarded real-AWS scripts | Explicit non-default profile, non-root STS identity, account ID as a command-line variable, no endpoint overrides or inherited Terraform CLI/state flags, interactive terminal and consent for apply/destroy | Cloud service costs, IAM least privilege, modified local configuration and production readiness |
| Default instance network | No SG ingress, VPC-only TCP 443 egress, private EC2 (disabled), IMDSv2 and encrypted EBS | Real AWS dataplane, OS security, runtime SSM reachability |
| Local integration verifier | Verifies actual Floci VPC, 2-AZ subnet placement, route associations, IGW, SG, IAM attached policy | Actual AWS implementation of IAM/routing; availability |
| No privileged Docker socket | Compose does not mount host Docker daemon; emulator only binds loopback | Complete safety of the Docker daemon or third-party images |
| Pinned supply chain | Terraform provider lockfiles, SHA-pinned Actions, pinned Floci `2.7.0` and UBI builder indexes, signed RPM updates | Absence of image vulnerabilities or image-signature verification |
| Browser Studio / venv / Docker | Host venv server binds loopback; optional Docker UI binds within the container but maps only 127.0.0.1 on the host, copies five allowlisted assets, runs read-only/non-root without socket mount; CSP and Host/Origin checks | Browser-OS compromise, Docker daemon privileges, or modified local Compose config |
| CI checks | Terraform configuration tests, real emulated API apply/verify/drift/destroy, Trivy and Gitleaks | Formal security assurance or real-world cloud behavior |

## Local threat boundary

The browser never invokes Terraform, Docker, `sudo`, AWS or libvirt. The recommended `make setup` creates only a project-local Python `.venv` and installs no PyPI packages. The Docker Studio route is optional and has a deny-by-default build context (no repository state, credentials or Git metadata). The reviewer runs CLI commands manually. The UI's pasted-output matching is **not cryptographic attestation**. Fixed-schema `probe.py` JSON with `vm: stopped` is a valid observation, not evidence that the Ubuntu guest is healthy.

The [Floci build recipe](../docker/floci.Dockerfile) preserves the official pinned multi-platform Floci 2.7.0 executable and UBI Micro filesystem, and upgrades `glibc`, `glibc-common` and `glibc-minimal-langpack` from the official signed UBI BaseOS repository. CVE-2026-146838 was reported against release 2.34-290.el9_9.2; the build requires at least 2.34-290.el9_9.3 for every affected package. It retains the RPM database, copies the patched root rather than overlaying old files, excludes the builder's package manager, and runs directly as the upstream application's UID 1001 (GID 0). The lab's loopback binding and no-socket boundary are unchanged. CI builds without cache, scans the exact image ID under the existing vulnerability policy, then requires the running container to use that ID. Signed package updates are time-dependent, not a bit-for-bit reproducible image build. There is no unpatched-image or unsigned-package fallback.

Existing healthy local Floci containers are reused by `make local-up`: this avoids disrupting a user's emulator state, but a previously started container may still use the old image. The first fresh start builds the patched image locally and needs Docker Compose v2 with build support and approved access to the official UBI repository. The default lab supports only its own local container and anonymous data volume; arbitrary host bind mounts and Docker socket access are not part of this patch. Never recreate a running emulator automatically to “make the version match.”

The isolated private subnets have **no default route, NAT or SSM endpoints**. The SSM IAM agent policy gives permission but not network reachability. EC2 is **off by default**; executing EC2 in Floci would require additional privileged configuration deliberately not included.

## Release and ongoing maintenance

The delivery workflow accepts only a successful main-push CI from this same repository and checks all six jobs for the triggering attempt. It uses no AWS credentials, only the scoped ephemeral GitHub token. GHCR candidate tags are unverified until the exact digest passes the same Trivy policy and isolated HTTP smoke test; only then may the verified SHA and `latest` tags be promoted. See [DELIVERY.md](DELIVERY.md).

- Commit provider lockfiles for both Terraform AWS roots and review Dependabot changes in PRs.
- Require CI checks and human review before merging when repository policy permits; branch protection settings are managed in GitHub and cannot be inferred from CI output.
- Keep Terraform state, `*.tfvars`, secrets, personal accounts and AWS credentials out of Git.
- No root AWS access keys. Use SSO, a dedicated AWS sandbox, budget alerts and manual account verification if choosing to explore real AWS; see [AWS_RUNBOOK.md](AWS_RUNBOOK.md).
- Security limitations from the historical [November 24 audit](SECURITY_AUDIT_2026-11-24.md) remain tracked; that review also includes a **different** CI/CD project, which is intentionally not modified here.
- An all-green pipeline means the **specified checks passed**, not that the system is immune to attacks.

## Final review additions

The committed-source archive rejects conventional private SSH key names,
credential files, tokens and PKCS#12 files in addition to state and `.tfvars`.
Git ignore rules are prevention aids, not a substitute for history scanning.
The Linux VM accepts an absolute or home-relative local base-image path and
a single public-key line, serialized as a YAML-safe JSON string. This is
input validation, not independent authentication of the guest base image.
The emulator integration scans the exact patched Floci image ID under the same
vulnerability policy before boot and verifies the running container's image ID. No real AWS resources are created by CI.
