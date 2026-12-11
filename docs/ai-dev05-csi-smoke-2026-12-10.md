# ai-dev05 Portworx CSI smoke evidence, December 10, 2026

Follow-up: Workbenches were enabled and the OpenShift AI workbench storage check passed on December 11. See [the workbench evidence](ai-dev05-workbench-csi-2026-12-11.md). The observations below describe the December 10 state.

## Environment observed

- OpenShift: 4.22.6.
- OpenShift AI Operator CSV: `rhods-operator.3.5.5`. `default-dsc` is Ready. Workbenches are configured as Removed, so a workbench storage check was not available.
- Portworx Enterprise: 3.7.2; Operator: 26.5.0. The `portworx` StorageCluster reported Running and installation Completed on three Ready storage nodes. Portworx reported all three storage nodes Online and a trial license with 31 days remaining at the time of this check.
- Each storage node reported a 200 GiB local pool. Portworx reported 600 GiB raw cluster capacity and 42 GiB used. This is raw capacity, not the effective space available to replicated volumes.
- Test StorageClass: `px-csi-replicated`, provisioner `pxd.portworx.com`, `repl: "2"`, `ReadWriteOnce` PVC, `Delete` reclaim policy.

## Disposable CSI test

The test used namespace `portworx-validation`, the 1 GiB PVC `portworx-csi-smoke`, and the repository's synthetic `known-passage.md` fixture.

1. The PVC bound to PV `pvc-061d13d5-4dfb-40a2-87da-a839b80d6892`. The PV CSI driver was `pxd.portworx.com`.
2. The first pod mounted the volume but could not write: `/data` was root-owned with mode `755`, while OpenShift assigned UID `1000980000`. The pod was admitted under `openshift-ai-inferenceservice-image-volume-scc`.
3. Recreating the disposable pod with the namespace-allowed `fsGroup: 1000980000` made `/data` group-writable. The fixture written to the volume had SHA-256 `d051c74fd224bcfa06411b6699cf39aea3a8613e8ea12b2a42a4549f8ab133af`, matching the local source file.
4. The pod was deleted and replaced with a different pod UID. The same PVC remained Bound, and the remounted file retained the matching SHA-256 checksum.
5. The test pod, PVC, ConfigMap, and PV were removed after the check. The `portworx-validation` namespace remains for follow-on validation.

**Result:** Direct Portworx CSI provisioning, non-root write with an allowed `fsGroup`, and persistence across pod replacement passed. This is a generic workload result. 

## Open paths

- Workbenches are Removed in this OpenShift AI installation. Select an available AI workload or coordinate enabling Workbenches before claiming that specific test.
- No Portworx bucket or COSI resource types appeared in `oc api-resources`. The live StorageCluster sets `spec.cosi.controller.enabled: true` but does not set `spec.cosi.enabled: true`. Its Stork args contain `webhook-controller: "true"`, not `px-object-controller: "true"`. The Portworx-managed object access path remains untested. The [Portworx Enterprise Object Service installation guide](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/installation) lists separate controller and backend credential steps.
- OpenShift AI S3 Connection API access, RAG retrieval from Portworx-backed storage, exact support-matrix compatibility, and post-trial licensing remain to be checked.
- The shared StorageCluster YAML repeats the `csi` and `secretsProvider` keys. Consolidate those fields before keeping it as a reusable reference; the live API object has `csi.enabled: true`, `csi.installSnapshotController: true`, and `secretsProvider: k8s`.
