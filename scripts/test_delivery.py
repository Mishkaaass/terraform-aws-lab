"""Offline tests for the CI/CD contract and sensitive-path packaging guard."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("package_release", ROOT / "scripts/package-release.py")
PACKAGE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PACKAGE)


class DeliveryContract(unittest.TestCase):
    def test_only_committed_safe_source_is_eligible(self):
        for name in ("README.md", "environments/aws/.terraform.lock.hcl",
                     "environments/aws/terraform.tfvars.example", "modules/network/main.tf"):
            self.assertTrue(PACKAGE.allowed(name), name)
        for name in ("terraform.tfstate", "x/terraform.tfstate.backup", "a.tfplan",
                     ".terraform/providers/a", ".git/config", "environments/aws/local.tfvars",
                     ".env", ".env.local", "private.pem", "reports/output.txt",
                     "keys/id_ed25519", "auth.token", "client.p12", "client.pfx",
                     "aws/credentials"):
            self.assertFalse(PACKAGE.allowed(name), name)

    def test_delivery_is_bound_to_verified_main(self):
        flow = (ROOT / ".github/workflows/cd.yml").read_text()
        for marker in ("workflow_run.conclusion == 'success'",
                       "workflow_run.event == 'push'",
                       "workflow_run.head_branch == 'main'",
                       "workflow_run.head_repository.full_name == github.repository",
                       "persist-credentials: false", "sbom: true", "provenance: mode=max",
                       "package-release.py", "scan-image.sh", "smoke-studio-image.sh",
                       "Publish verified source bundle", "actions: read", "packages: write"):
            self.assertIn(marker, flow)
        self.assertLess(flow.index("Pull, scan and smoke"), flow.index("Recheck main before promoting"))
        self.assertNotIn("id-token: write", flow)
        self.assertNotIn("terraform apply", flow)
        self.assertNotIn("aws-apply", flow)

    def test_emulator_scanned_before_boot_and_local_vm_inputs_bounded(self):
        flow = (ROOT / ".github/workflows/ci.yml").read_text()
        self.assertLess(flow.index("Scan exact pinned Floci runtime"),
                        flow.index("Boot free local AWS API emulator"))
        self.assertIn('sh scripts/scan-image.sh "$exact"', flow)
        self.assertIn("docker compose build --pull --no-cache floci", flow)
        self.assertIn("docker compose up --no-build --pull never -d floci", flow)
        self.assertIn("FLOCI_IMAGE_ID", flow)
        self.assertIn("docker inspect", flow)
        template = (ROOT / "environments/libvirt/cloud-init.yaml.tftpl").read_text()
        variables = (ROOT / "environments/libvirt/variables.tf").read_text()
        self.assertIn("$"+"{jsonencode(ssh_public_key)}", template)
        self.assertIn('startswith(var.base_image_path, "/")', variables)
        self.assertIn('startswith(var.base_image_path, "~/")', variables)
        self.assertIn('!strcontains(trimspace(var.ssh_public_key), "\\n")', variables)
        self.assertIn('!strcontains(trimspace(var.ssh_public_key), "\\r")', variables)

    def test_floci_patch_is_pinned_signed_and_isolated(self):
        recipe = (ROOT / "docker/floci.Dockerfile").read_text()
        compose = (ROOT / "compose.yaml").read_text()
        ignore = (ROOT / "docker/floci.Dockerfile.dockerignore").read_text()
        self.assertIn("FROM floci/floci:2.7.0@sha256:a1e100040c3930a17ac3cf475a26688bd9c11b87ddfed37a3064259312338687", recipe)
        self.assertIn("FROM redhat/ubi9:9.9@sha256:3fe9cb1e41ae96bc810fd250c173acc5ec8e4fca154f9888c8d5f33b37d80bb4", recipe)
        self.assertIn("--setopt=ubi-9-baseos-rpms.gpgcheck=1", recipe)
        self.assertIn("--setopt=ubi-9-baseos-rpms.sslverify=1", recipe)
        self.assertIn("upgrade glibc glibc-common glibc-minimal-langpack", recipe)
        self.assertIn('rpm.labelCompare(tuple(evr), ("0", "2.34", "290.el9_9.3")) >= 0', recipe)
        self.assertIn("rpm --root /rootfs -q --qf", recipe)
        self.assertIn("len(evr) == 3", recipe)
        self.assertIn("FROM scratch", recipe)
        self.assertIn("COPY --from=patch /rootfs/ /", recipe)
        self.assertIn("USER 1001:0", recipe)
        self.assertIn("image: terraform-aws-lab-floci:2.7.0-patched", compose)
        self.assertIn("pull_policy: build", compose)
        self.assertIn("127.0.0.1:4566:4566", compose)
        self.assertNotIn("/var/run/docker.sock:", compose)
        self.assertEqual([line for line in ignore.splitlines()
                          if line and not line.startswith("#")], ["*"])
        for forbidden in ("--nogpgcheck", "sslverify=0", "COPY . ", ":latest"):
            self.assertNotIn(forbidden, recipe)

    def test_smoke_does_not_connect_to_external_network_or_host(self):
        smoke = (ROOT / "scripts/smoke-studio-image.sh").read_text()
        for marker in ("--network none", "--read-only", "--cap-drop ALL",
                       "--user 65532:65532", "no-new-privileges", "/terraform.tfstate"):
            self.assertIn(marker, smoke)
        for marker in ("--privileged", "--network host", "docker.sock", "--publish"):
            self.assertNotIn(marker, smoke)


if __name__ == "__main__":
    unittest.main()
