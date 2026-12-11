# ai-dev05 OpenShift AI workbench on Portworx, December 11, 2026

## Setup

- Cluster: OpenShift 4.22.6, OpenShift AI Operator `rhods-operator.3.5.5`, Portworx Enterprise 3.7.2.
- Workbenches were initially Removed. The `default-dsc` `spec.components.workbenches.managementState` was set to `Managed`. The Workbenches component and `default-dsc` both reported Ready afterward.
- Namespace: `portworx-validation`.
- OpenShift AI resource: `Notebook` named `portworx-workbench`, using the RHOAI `s2i-minimal-notebook:3.5` image. The Notebook controller created StatefulSet `portworx-workbench` and pod `portworx-workbench-0`.
- The Notebook mounted PVC `portworx-workbench` at `/opt/app-root/src/portworx-smoke` and a ConfigMap containing `fixtures/known-passage.md` at `/opt/app-root/src/fixture`.
- The 1 GiB PVC used StorageClass `px-csi-replicated` and bound to PV `pvc-cdaca2ee-7b0c-42af-a90a-6defbb693932`. The PV CSI driver was `pxd.portworx.com`.
- The pod ran under OpenShift `restricted-v2` with assigned UID `1000980000`. The Notebook pod template set the namespace-allowed `fsGroup: 1000980000` so its non-root container could write to the volume.

## Observed result

1. The workbench reported one Ready replica. Its pod copied `known-passage.md` from the fixture ConfigMap to the Portworx mount.
2. The file on the mount had SHA-256 `d051c74fd224bcfa06411b6699cf39aea3a8613e8ea12b2a42a4549f8ab133af`, matching the repository fixture. The first pod UID was `2ec9493e-2180-4f5f-8881-0755af059de9`.
3. Deleting the Notebook-managed pod caused the StatefulSet to recreate it with UID `41a8f493-7ba4-4027-8614-eb17ca4612c9`. The PVC UID remained `cdaca2ee-7b0c-42af-a90a-6defbb693932` and stayed Bound.
4. The replacement workbench pod read the file from the same mount with the same SHA-256 checksum. Its SCC remained `restricted-v2`.
5. After the test, `default-dsc` was Ready with Workbenches Managed, and the Portworx StorageCluster remained Running with installation Completed.

**Result:** The OpenShift AI workbench CSI storage check passed. A RHOAI-managed Notebook used a Portworx-provisioned PVC, wrote known bytes, and retained them across pod replacement. This does not yet show S3 Connection API access or RAG ingestion and retrieval.

## Resources retained for follow-on tests

The Workbenches component remains Managed. The disposable `portworx-workbench` Notebook, its PVC, and the fixture ConfigMap remain in `portworx-validation` for the S3 connection and RAG fixture checks. Remove them when those checks are complete.
