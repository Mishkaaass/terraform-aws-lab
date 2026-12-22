# Preserve the exact official Floci native executable and runtime filesystem.
# UBI Micro has no package manager: use an isolated, digest-pinned UBI builder.
FROM floci/floci:2.7.0@sha256:a1e100040c3930a17ac3cf475a26688bd9c11b87ddfed37a3064259312338687 AS upstream
FROM redhat/ubi9:9.9@sha256:3fe9cb1e41ae96bc810fd250c173acc5ec8e4fca154f9888c8d5f33b37d80bb4 AS patch
USER 0
COPY --from=upstream / /rootfs/
# Only official signed UBI BaseOS RPMs; no weak dependencies or unsigned fallback.
# Refuse to build unless all three packages include the fix reported by Trivy.
RUN dnf -y --installroot /rootfs --releasever=9 \
      --setopt=reposdir=/etc/yum.repos.d/ \
      --disablerepo='*' --enablerepo=ubi-9-baseos-rpms \
      --setopt=ubi-9-baseos-rpms.gpgcheck=1 \
      --setopt=ubi-9-baseos-rpms.sslverify=1 \
      --setopt=install_weak_deps=False --nodocs \
      upgrade glibc glibc-common glibc-minimal-langpack \
    && for package in glibc glibc-common glibc-minimal-langpack; do \
         version="$(rpm --root /rootfs -q --qf '%{EPOCHNUM} %{VERSION} %{RELEASE}\n' "$package")" || exit 1; \
         printf '%s %s\n' "$package" "$version"; \
         python3 -c 'import rpm, sys; evr = sys.argv[1].split(); sys.exit(0 if len(evr) == 3 and rpm.labelCompare(tuple(evr), ("0", "2.34", "290.el9_9.3")) >= 0 else 1)' "$version" || exit 1; \
       done \
    && dnf -y --installroot /rootfs clean all \
    && chown 1001:0 /rootfs/app /rootfs/app/data \
    && chmod g+rwX /rootfs/app /rootfs/app/data

# Copy the patched filesystem as a new root (including the genuine RPM database).
# No old filesystem overlay, package-manager stage, local repo files or credentials.
FROM scratch
COPY --from=patch /rootfs/ /
ENV PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    container=oci \
    FLOCI_VERSION=2.7.0 \
    FLOCI_STORAGE_PERSISTENT_PATH=/app/data \
    LD_LIBRARY_PATH=/app
LABEL org.opencontainers.image.title="Floci 2.7.0 (local UBI security patch)" \
      org.opencontainers.image.source="https://github.com/Mishkaaass/terraform-aws-lab" \
      org.opencontainers.image.base.name="floci/floci:2.7.0@sha256:a1e100040c3930a17ac3cf475a26688bd9c11b87ddfed37a3064259312338687"
WORKDIR /app
VOLUME /app/data
EXPOSE 4566
# The default lab never mounts the Docker socket or host state paths.
# Start directly as the same UID/GID that the official entrypoint drops to.
USER 1001:0
HEALTHCHECK --interval=5s --timeout=3s --retries=5 --start-period=10s --start-interval=50ms CMD ["/usr/local/bin/healthcheck.sh"]
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["/app/application", "-Dquarkus.http.host=0.0.0.0", "-Dfloci.security.allow-unsafe-network-exposure=true"]
