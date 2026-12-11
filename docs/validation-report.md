# Portworx and OpenShift AI validation on ai-dev05

December 11, 2026 · [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269)

## Result against the ticket

**Deployment and data access: qualified pass.** On OpenShift 4.22.6, Portworx Enterprise 3.7.2 and Operator 26.5.0 ran on three storage nodes while OpenShift AI 3.5.5 reported Ready. An OpenShift AI workbench used a Portworx CSI volume, wrote a known file, and read identical bytes after its pod was replaced. This demonstrates end-to-end data access from Portworx storage into an OpenShift AI workload. The installation required AWS permissions and StorageCluster placement configuration; a clean default installation was not demonstrated. No pre-install OpenShift AI health snapshot was recorded, so coexistence is based on the observed healthy concurrent state and workbench test. Portworx used a trial license. See the [cluster evidence](ai-dev05-csi-smoke-2026-12-10.md) and [workbench evidence](ai-dev05-workbench-csi-2026-12-11.md).

**Connection API gap analysis: completed from product documentation.** The tested Portworx CSI volume was attached through a Kubernetes StorageClass and PVC. OpenShift AI's Connection API was not involved in that path. OpenShift AI 3.5 documents an S3-compatible connection type for external object storage; this capability was assessed from documentation and was not tested against a Portworx-managed bucket on ai-dev05. Portworx Object Service was not installed or required for the CSI result.

## Validated reference path

```text
OpenShift AI Notebook (restricted-v2, UID 1000980000)
    → PVC (px-csi-replicated, 1 GiB, fsGroup 1000980000)
    → Portworx CSI (pxd.portworx.com)
    → Portworx storage nodes with AWS gp3 backing devices
```

The Notebook `portworx-workbench` mounted the PVC in `portworx-validation`. The source fixture and the file on the PVC both had SHA-256 `d051c74fd224bcfa06411b6699cf39aea3a8613e8ea12b2a42a4549f8ab133af`. After pod replacement, the PVC stayed Bound and the file checksum still matched. An allowed `fsGroup` was needed because the initial root-owned volume was not writable by the assigned non-root UID. The [smoke-test runbook](smoke-test-runbook.md) provides the CSI check commands and a workbench procedure.

For a customer deployment, select a [Portworx CSI StorageClass](https://docs.portworx.com/portworx-enterprise/reference/storageclass), create a PVC in the OpenShift AI project, attach it to the workload, set a namespace-allowed `fsGroup` if volume permissions require it, and verify data after a workload restart. Portworx's [supported Kubernetes versions](https://docs.portworx.com/portworx-enterprise/support-matrix/supported-kubernetes-versions) list Enterprise 3.7.2 with Operator 26.5.0 or later on OpenShift 4.22, verified up to 4.22.22. Confirm the target node kernel and the full platform combination against the current support matrix before reusing this pattern. The trial license must be replaced for continued use.

## Connection API coverage and gaps

- **Portworx CSI volume: tested.** Kubernetes attaches the PVC to the workbench. The Connection API does not create or mount the volume.
- **Direct S3-compatible object storage: documented capability, untested here.** [OpenShift AI 3.5 connections](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects) provide an `s3` connection Secret with endpoint, bucket, credentials, and optional region. Connections are scoped to the workload's namespace. A direct connection to AWS S3 or another compatible endpoint says nothing about Portworx-managed object access.
- **Portworx Object Service: optional and untested here.** [Portworx documents this feature as Early Access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object). It manages bucket access backed by AWS S3 or Pure FlashBlade. If adopted later, map its generated bucket-access Secret into an OpenShift AI S3 connection and handle credential rotation; that integration would need its own live test.
- **Custom RAG jobs and agents: workload-specific wiring.** The documented Connection API consumers are Notebook, InferenceService, and LLMInferenceService. A custom ingestion job or agent must be configured to use the Portworx PVC or receive and use a suitable Secret. Creating an S3 connection alone does not establish that path.

The workbench check establishes storage access for an AI workload. RAG indexing, retrieval, and agent execution were not tested on ai-dev05. Those would require separate evidence before making claims about an end-to-end RAG or agent application.

## Publication status

This is a draft reference architecture and validation result. Review the installation configuration and support details with the Portworx and platform owners before customer publication. The tested Notebook, PVC, and fixture ConfigMap remain in `portworx-validation` until the test owner removes them.
