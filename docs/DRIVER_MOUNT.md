# Publisher-owned ODBC driver mount

For a first installation, [set up the OpenCheque CLI on Linux](LINUX_INSTALL.md). Check the [tools and inputs for your role](ONBOARDING_TOOLS.md) before running the commands below.

Use `oc connect driver add` to inventory an already installed, licensed Linux 64-bit vendor driver. It does not download, execute or redistribute the driver and does not establish vendor licensing rights. Preserve the vendor licence and install instructions with your bundle.

Start in a private working directory on the machine where the licensed driver is installed. Set `DRIVER_VENDOR` to `oracle` or `mssql`, `DRIVER_VERSION` to the installed version, and `DRIVER_DIRECTORY` to the directory containing the vendor bundle. Set `DRIVER_LIBRARY` to the driver library’s path relative to that directory.

~~~bash
umask 077
DRIVER_OUTPUT="$PWD/driver-registration"
oc connect driver add --vendor "${DRIVER_VENDOR:?}" --version "${DRIVER_VERSION:?}" \
  --directory "${DRIVER_DIRECTORY:?}" --library "${DRIVER_LIBRARY:?}" --out "$DRIVER_OUTPUT"
~~~

1. Review `driver-manifest.json`. From the source directory, run `sha256sum --check "$DRIVER_OUTPUT/SHA256SUMS"`. Verify the original package against the vendor's published checksums/signatures as well. The generated manifest records local bytes; it is not a vendor signature.
2. Install the vendor's documented runtime dependencies in a derived Opencheque image, pinned to reviewed versions. Verify the base image signature/SBOM first. Oracle Instant Client requires its Basic/Basic Light libraries and a compatible libaio; Microsoft Driver 18 requires its resource directory and documented OpenSSL/UnixODBC dependencies. A single shared library alone is insufficient.
3. Mount the entire source_directory read-only at /opt/opencheque/driver, and this odbcinst.ini read-only at /run/odbc/odbcinst.ini. Set ODBCSYSINI=/run/odbc and LD_LIBRARY_PATH=/opt/opencheque/driver (append vendor library subdirectories if required). Do not enable ODBC tracing.
4. For Kubernetes, populate a publisher-controlled PVC with the reviewed bundle. Use the chart's readOnlyVolumes for that PVC and configMounts for the odbcinst.ini ConfigMap. Do not use a hostPath. Restrict write access to the PVC to your release pipeline. For Podman, use two read-only bind mounts at the same target paths.
5. Project database credentials, CA certificates and Oracle trust wallets through your secret provider/ESO. Those files belong in separate secret mounts, never the driver bundle or image.
6. Run oc connect validate, oc connect test --privileges and oc connect test --canaries inside the exact image with these mounts and the same UID as the publisher node. Sign the node's binding digest only after the mapping passes. Restart with new mounts and rerun admission on driver or credential rotation.
7. If baking the reviewed bundle into a derived image instead, copy it to /opt/opencheque/driver and install the same odbcinst.ini and environment. Generate a new SBOM, sign the derived image and verify that signature before deployment. The base image signature does not cover your derived image.

The generated driver registration contains only the selected vendor. PostgreSQL's open-source Unicode driver is included in the base image; merge its package-provided registration if one container intentionally uses both. MySQL/Db2 runtime admission is not yet certified.
