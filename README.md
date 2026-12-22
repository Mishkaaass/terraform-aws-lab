# Terraform AWS Lab — Infrastructure Engineering Platform

**A hands-on Infrastructure as Code platform for designing, testing, and troubleshooting secure AWS-style infrastructure in a safe, reproducible local environment.**

Terraform AWS Lab combines **Terraform, Floci, Docker, Python, GitHub Actions, and an interactive Infrastructure Studio** into a practical learning platform. It demonstrates how engineers design VPC networks, isolate public and private subnets, configure routing and IAM, enforce security controls, detect infrastructure drift, and verify recovery.

Explore the architecture in the browser, experiment with design decisions, and validate real Terraform resource changes against a **local AWS API emulator** — **without an AWS account**. The emulator is not real AWS networking, and the CI pipeline deliberately **does not deploy to AWS**.

*Developed by Moshe Bogo*

[![CI](https://github.com/Mishkaaass/terraform-aws-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/Mishkaaass/terraform-aws-lab/actions/workflows/ci.yml) [![CD](https://github.com/Mishkaaass/terraform-aws-lab/actions/workflows/cd.yml/badge.svg)](https://github.com/Mishkaaass/terraform-aws-lab/actions/workflows/cd.yml) [![AWS deployment: Manual](https://img.shields.io/badge/AWS%20deployment-manual%20opt--in%20only-lightgrey)](docs/AWS_RUNBOOK.md) [![Release](https://img.shields.io/github/v/release/Mishkaaass/terraform-aws-lab)](https://github.com/Mishkaaass/terraform-aws-lab/releases/latest) [![License: MIT](https://img.shields.io/github/license/Mishkaaass/terraform-aws-lab)](LICENSE)

<sub><strong>Technology stack</strong></sub>

[![Terraform](https://img.shields.io/badge/Terraform-844FBA?style=flat&logo=terraform&logoColor=white)](environments/)
[![AWS IaC lab](https://img.shields.io/badge/AWS%20IaC%20lab-FF9900?style=flat)](docs/AWS_RUNBOOK.md)
[![Floci](https://img.shields.io/badge/Floci-14775F?style=flat)](environments/floci/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)](engineering-lab/serve.py)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)](compose.yaml)
[![KVM / libvirt](https://img.shields.io/badge/KVM%20%2F%20libvirt-607D8B?style=flat)](environments/libvirt/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?style=flat&logo=githubactions&logoColor=white)](.github/workflows/)
[![Trivy](https://img.shields.io/badge/Trivy-1904DA?style=flat)](scripts/scan-image.sh)
[![Gitleaks](https://img.shields.io/badge/Gitleaks-D64B4B?style=flat)](.github/workflows/ci.yml)


![Infrastructure Studio — interactive Terraform AWS network topology and component inspector](docs/assets/infrastructure-studio-system-map.png)

*Actual Infrastructure Studio interface — explore the VPC, public/private subnets, routes, security groups, and IAM. The visual topology is educational, not live AWS telemetry.*

## Start in 60 seconds — choose one

| Your OS | Browser Studio | Real local Terraform / Floci lab |
| --- | --- | --- |
| **Linux** | Native Python or Docker | Native Ubuntu/Linux (CI reference) |
| **Windows** | Ubuntu WSL 2 or Docker Desktop | Ubuntu WSL 2 + Docker Desktop integration |
| **macOS** | Native Python or Docker Desktop (Intel / Apple silicon) | Optional native CLI route; Ubuntu fallback |

The optional real Linux VM lab uses KVM/libvirt on a suitable Linux host, not native Windows/macOS virtualization. Linux CI verifies the reference runtime; Windows/macOS and every CPU combination have not been independently runtime-certified.

Choose your operating system and expand its instructions.

| Linux | macOS | Windows |
| :---: | :---: | :---: |
| [🐧 **Linux →**](#linux) | [🍎 **macOS →**](#macos) | [🪟 **Windows →**](#windows) |

<a id="linux--native-ubuntu--debian"></a>

### Linux

<details>
<summary><strong>🐧 Ubuntu / Debian — local Studio and Terraform lab (recommended)</strong></summary>

[Linux prerequisites and installation guide](docs/linux.md).

**Recommended: project-local Python `.venv`.** Requirements: Python **3.11+** with `venv` support, Git, Make and a browser. **No AWS account, Docker or Python package downloads needed** to explore.

```bash
git clone https://github.com/Mishkaaass/terraform-aws-lab.git
cd terraform-aws-lab
make requirements      # see required vs optional tools; read-only
make setup             # creates/reuses .venv (NO external Python packages)
make studio            # launches using .venv/bin/python
```

Open **http://127.0.0.1:8765/**; stop with `Ctrl+C`. `make studio` also runs setup automatically and reuses an already-running Studio. **Never use `sudo pip` or install dependencies into system Python.** `requirements.txt` intentionally lists **zero third-party packages** because this UI uses only the Python standard library.

**Alternative: Docker browser-only UI**, if Docker Engine/Desktop and Compose are already installed:

```bash
make studio-docker      # same UI, isolated image; no .venv required
```

Both serve on **127.0.0.1:8765**; run only one at a time. The Docker image contains only public UI assets, with no repository state or credentials. It does **not** run Terraform or Floci automatically. For a beginner-friendly comparison and OS-specific prerequisites, see **[RUN REQUIREMENTS](docs/REQUIREMENTS.md)**.

</details>

<a id="macos--native-studio-intel--apple-silicon"></a>

### macOS

<details>
<summary><strong>🍎 Intel / Apple Silicon — native Studio or Linux VM</strong></summary>

Install [Python 3.11+](https://www.python.org/downloads/) and Git / Make (Apple Command Line Tools). If Homebrew is already installed, `brew install python` is an alternative. In macOS Terminal:

```bash
git clone https://github.com/Mishkaaass/terraform-aws-lab.git
cd terraform-aws-lab
make requirements
make setup
make studio
```

Open **http://127.0.0.1:8765/**. No AWS account or Docker is needed for the Python Studio. If you prefer Docker Desktop, stop the Python server and run `make studio-docker` instead.

For the optional native Terraform/Floci lab, use the pinned compatible Terraform version, AWS CLI v2, GNU Bash/coreutils and a local Docker Desktop engine as described in the [macOS runbook](docs/macos.md). Start with mock tests and a reviewed plan; use a dedicated Ubuntu VM/host if the toolchain or provider is not compatible. Do not bypass provider checksums or account guards. The separate KVM guest exercise is Linux-only.

</details>

<a id="windows--ubuntu-wsl-2--docker-desktop"></a>

### Windows

<details>
<summary><strong>🪟 Windows 10 / 11 — Ubuntu WSL 2 or Docker Desktop</strong></summary>

Install [Ubuntu WSL 2](https://learn.microsoft.com/en-us/windows/wsl/install) and open Ubuntu once to create your non-root Linux user. In PowerShell, check `wsl -l -v` shows version 2 for Ubuntu. In the **Ubuntu terminal** (not PowerShell), install Python 3.11+ with venv, Git and Make, then run:

```bash
git clone https://github.com/Mishkaaass/terraform-aws-lab.git
cd terraform-aws-lab
make requirements
make setup
make studio
```

Open **http://127.0.0.1:8765/** in your Windows browser. For the real local Terraform exercises, install the version in `.terraform-version` and AWS CLI v2 inside Ubuntu. Install and start [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) with Ubuntu WSL integration enabled, then follow the hands-on commands below **inside Ubuntu**. Keep the clone and Terraform state in the Linux filesystem.

**Alternative, browser-only:** With Git and Docker Desktop already installed, use native PowerShell (no host Python required):

```powershell
git clone https://github.com/Mishkaaass/terraform-aws-lab.git
cd terraform-aws-lab
docker compose --profile studio up --build studio
```

Open the same URL. This starts only the Studio, not the emulator. Stop with Ctrl+C. The full VM exercise needs a separate suitable Linux KVM host.

[Windows setup, CLI prerequisites and troubleshooting](docs/windows.md).

</details>

## Explore the Studio

**First visit — follow the tabs in order:**

| Tab | Do this | You will understand |
| --- | --- | --- |
| **1 · System Map** | Click VPC → private subnet → security group → IAM | What connects to what, and why |
| **2 · Design Sandbox** | Select *Example 1: Why can't my EC2 use SSM?*; then Example 2 | How network routes differ from IAM permissions |
| **3 · Run the Real Lab** | Read **Step Zero**; then run Checkpoint 1 in a second terminal | How to test and observe Terraform safely |
| **4 · Incident Cases** | Diagnose a failure using recorded logs and source | How to reason from evidence |

**Optional last checkpoint:** If `probe.py` reports `floci: up`, `vm: stopped` and `health: unknown`, that's a valid read-only observation; the Ubuntu KVM guest is optional. Paste that JSON into **Local Machine Snapshot** and click **SHOW LOCAL STATUS** to validate the format and complete Checkpoint 7. This does not claim the VM is healthy.

The **Design Sandbox changes only a browser simulation**. Its example values are **not shell commands**. The Studio does not run Terraform, Docker or AWS commands for you.

## The architecture — what are we building?

```mermaid
flowchart TB
    U["Reviewer / engineer"] --> UI["Infrastructure Studio · browser only"]
    U --> TF["Terraform CLI · desired configuration"]
    TF --> F["Floci provider root · local-only API"]
    TF -. "separate guarded workflow" .-> A["Real AWS sandbox · optional"]
    F --> L["Floci emulator · 127.0.0.1:4566"]
    F <--> S[("Local Terraform state")]
    L --> V["VPC · 10.42.0.0/16"]
    V --> P["2 public subnets · 2 AZs · route to IGW"]
    V --> I["2 isolated private subnets · no NAT/default route"]
    V --> SEC["Security group · no inbound, VPC-only HTTPS egress"]
    V --> IAM["IAM role · SSM permission, not network access"]
    V -. "compute OFF by default" .-> EC2["Private EC2 · config-tested only"]
```

| Component | Why it exists |
| --- | --- |
| **VPC / Subnets** | Divide the network; 2 public and 2 private subnets across two availability zones |
| **Routes / Internet Gateway** | Public subnets have an IGW route; private subnets have **no default internet route** |
| **Security Group** | Restricts instance traffic: **no inbound**, only TCP 443 to the VPC CIDR |
| **IAM / SSM** | Gives the *permission* for remote management; SSM still needs reachable endpoints |
| **Terraform state + plan** | State remembers managed resources; Plan compares the desired design with what exists |
| **Floci vs KVM** | Floci emulates the AWS *API*; the separate optional libvirt Ubuntu VM is a real local guest |

The default local deployment **does not run an EC2 instance** and does not mount the Docker socket into Floci. Browser outcomes, mock tests and Floci behavior **do not prove real AWS networking or IAM enforcement**.

## Hands-on local lab (optional, no AWS account)

In a **second terminal** in this repository, after reviewing [RUN REQUIREMENTS](docs/REQUIREMENTS.md). Terraform, Docker and AWS CLI are **external executables**, not Python packages installed in `.venv`:

```bash
make doctor          # READ ONLY: see what is installed, working and missing
make test            # tests Terraform rules; no Docker or AWS required
make local-up        # start/reuse Floci at 127.0.0.1:4566 (Docker needed if stopped)
make local-plan      # inspect the proposed resource changes
make local-apply     # CHANGES local Floci/state; review plan and approve manually
make local-verify    # independently query created VPC, subnets and security group
make local-drift     # CHANGES a local VPC tag; detects, guards, repairs with consent
```

**Use one command at a time.** At each checkpoint in the browser: read *why*, copy the command, run it yourself, inspect the output, and optionally paste **non-sensitive** output to check its expected marker. A marker check is **not proof** that the command ran correctly.

`make` commands automatically prefer the project's **Terraform 1.17.2** at `~/.local/opt/terraform/1.17.2/terraform`, otherwise an installed compatible **1.17.x**. They do not alter your global `PATH` or download software. If the correct version is missing, `make doctor` explains what to fix.

**Already built it?** A plan showing **`No changes` is success**. You do not need to rerun `apply` or `drift` just to complete the UI. Floci can be reused even when your user cannot access Docker, as long as its localhost API is healthy.

### Common beginner issues

| Message | What it means / safe next action |
| --- | --- |
| `Unsupported Terraform Core version` | Run `make test`, not a globally installed old `terraform`; check `make doctor` |
| `permission denied ... docker.sock` | Docker access is missing. If Floci is already healthy, `make local-up` reuses it; otherwise use an approved isolated Docker setup. **Never chmod the socket to 666.** |
| `InvalidVpcID.NotFound` | Terraform state may remember a VPC that the emulator lost. **Stop**, inspect `make doctor` and a read-only plan; do not delete state or force apply. |
| `KVM VM: shut off` | Normal for this lab. The separate Ubuntu VM is optional and independent from Floci. |

## CI/CD — verified delivery without cloud deployment

```mermaid
flowchart LR
    PR[Pull request] --> CI[Six CI quality and security gates]
    CI --> M[Protected main]
    M --> MC[CI on merged main]
    MC --> CD[CD builds Studio with SBOM and provenance]
    CD --> D[Candidate registry digest]
    D --> S[Trivy and isolated exact-image smoke]
    S --> V[Verified GHCR digest and source bundle]
    V -. "manual sandbox approval only" .-> AWS[Real AWS - optional]
```

Every successful main push can trigger CD. The pipeline verifies all six jobs from the exact triggering CI attempt, builds the Studio image, scans and smoke-tests the published digest in a disposable isolated container, and promotes verified tags only after rechecking current main. The GitHub Actions delivery artifact contains the exact committed source, SHA256 checksums and delivery evidence, never untracked state or plans. A candidate tag is **not** an approved release. Stable GitHub Releases remain deliberate snapshots. See [delivery runbook](docs/DELIVERY.md) for permissions, verification and limitations.

CD delivers a Studio container and an IaC source artifact; it **never applies Terraform to real AWS**. No cloud credentials are used.

## Project layout and safety

```text
engineering-lab/       Browser Studio, safe static server, diagnostics
modules/               Reusable network / security / identity / compute
environments/floci/    Local emulated AWS, isolated Terraform state
environments/aws/      Separate guarded real-AWS sandbox (never automatic)
environments/libvirt/  Optional independent Ubuntu/KVM VM
scripts/               Local checks, guarded drift exercise, AWS safety checks
.github/workflows/     CI quality/security gates + verified Studio/IaC delivery
docs/                  Detailed architecture, VM guide and AWS safety runbook
```

Real AWS deployment is **not part of this quick start**. It requires a separate sandbox account, account-ID verification, cost controls and deliberate approval; read [AWS_RUNBOOK.md](docs/AWS_RUNBOOK.md) first. No CI job deploys to real AWS.

For deeper explanations, see [RUN REQUIREMENTS](docs/REQUIREMENTS.md), the [Studio guide](engineering-lab/README.md), [architecture decisions](docs/ARCHITECTURE.md), [optional Ubuntu VM](docs/LOCAL_VM.md) and [security model](docs/SECURITY.md) and [security policy](SECURITY.md).

**Review criterion:** Can a new engineer explain why the private subnet has no internet path, distinguish IAM from connectivity, run the mock tests, verify emulated resources, and diagnose drift **without ever touching production AWS**?
