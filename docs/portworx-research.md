# Portworx and OpenShift AI data layer: research and validation outline

Research date: November 24, 2026. Status updated December 11, 2026.

Primary issue: [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269)

## Purpose and status

The issue asks for a validated, published reference architecture showing how Portworx storage connects to the OpenShift AI data layer for RAG and agentic workloads. Its two acceptance criteria are a clean deployment alongside OpenShift AI with end-to-end data access, and a gap analysis of Connection API coverage.

This note preserves the initial research and proposed checks. The [ai-dev05 validation report](validation-report.md) records the completed workbench test and Connection API gap analysis. The broader data partner initiative discusses RAG and agent workloads, which were not tested here.

The ticket mentions S3-compatible data access but does not identify the object backend or require Portworx Object Service. The CSI path is a Portworx storage test. A direct connection to an external S3 endpoint would be a Connection API test unless Portworx manages that access. The CSI path passed on ai-dev05; no live S3 test was run there.

## Earlier ai-dev02 inventory (November 25, 2026)

Read-only OpenShift checks found OpenShift 4.21.16 and the OpenShift AI Operator 3.5.2. The only StorageClasses were gp2-csi and gp3-csi, both provisioned by AWS EBS. No Portworx namespace, installed Operator, or Portworx CRDs were found. The certified Operator catalog offered portworx-certified, stable channel, with Portworx Operator 26.5.0.

The OpenShift AI DataScienceCluster was NotReady because AI Gateway had no ready deployment. Its workbench, Ray, and AI pipelines components reported ready; OGX was configured as removed. These are baseline observations made before a Portworx installation, so they are not evidence of a Portworx conflict.

At the time of this research, the [Portworx compatibility matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/operator-openshift-upgrade-path) listed OpenShift 4.21.42 for Portworx Enterprise 3.7.2 and Operator 26.5.0 or later. The supported Portworx version for ai-dev02's OpenShift 4.21.16 must be confirmed before deployment. This validation also requires a Portworx installation, license, and backing storage. A live S3 test additionally requires an identified object backend.

## Main finding: CSI storage and S3 access are distinct

**Persistent volumes.** Portworx Enterprise supplies Kubernetes volumes through its CSI driver and StorageClasses. OpenShift AI can attach cluster storage to a workbench. This path uses a StorageClass and PVC; the Connection API is not the interface for attaching a volume. A suitable test is a Portworx-backed workbench PVC, followed by a write, workbench restart, and read. A vector database PVC can be tested separately if it is part of the chosen RAG architecture. [Portworx StorageClass reference](https://docs.portworx.com/portworx-enterprise/reference/storageclass)

**Object data.** Portworx does not provide a native S3 object store. OpenShift AI can connect directly to a compatible external endpoint. If Portworx Object Service is included, it provisions or imports access to a bucket backed by **AWS S3 or Pure FlashBlade** and supplies a bucket-access Secret to applications. Portworx labels Object Service **Early Access** and says it should not be used in production. [Portworx Object Service](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object) · [Portworx reference architecture](https://docs.portworx.com/ra-portworx-red-hat-openshift-bare-metal.pdf) · [Application bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/application-setup)

These paths can be combined if the chosen environment includes Object Service: Portworx CSI backs a workbench or vector database volume, while Object Service manages access to an external bucket used by an OpenShift AI S3 connection. If the workbench connects directly to the external bucket, report that as S3 Connection API coverage rather than Portworx-managed object access.

## What the OpenShift AI Connection API covers

OpenShift AI [3.5 documents a built-in S3 connection type](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects), matching the selected ai-dev05 cluster's installed minor version. Connections are project-scoped Kubernetes Secrets annotated with `opendatahub.io/connection-type-protocol: s3`. The documented consumer types include workbenches, InferenceService, and LLMInferenceService. An S3 connection stores the endpoint, bucket, access key, secret key, and optionally region.

**Documented coverage:** An existing S3-compatible AWS S3 or FlashBlade endpoint should be representable using the built-in S3 connection type. This is an inference from the documented protocol and fields, not a Portworx compatibility result. A live read would be needed to claim successful access to a specific endpoint. Direct access to an external endpoint does not establish that Portworx managed the bucket or credentials.

**Conditional credential mapping:** If Object Service is tested, a Portworx PXBucketAccess Secret exposes keys including `endpoint`, `bucket-id`, `access-key-id`, `secret-access-key`, and `region`. The OpenShift AI S3 connection schema expects `AWS_S3_ENDPOINT`, `AWS_S3_BUCKET`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and optionally `AWS_DEFAULT_REGION`, plus its protocol annotation. The reference deployment would need a separate OpenShift AI connection Secret with mapped values and a documented rotation process. Editing a Portworx-managed Secret in place should not be the default pattern. [Portworx bucket-access Secret](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets)

**Other workload gap:** The Connection API documentation lists specific consumers; it does not establish automatic credential injection into every RAG or agent framework. A custom ingestion job or agent may need an explicit Secret reference and S3 client configuration. The OpenShift AI pipeline server also asks for its own S3 object-storage settings. Test and document each actual consumer instead of treating creation of one connection as end-to-end integration.

Connection Secrets are namespace-scoped. Endpoint reachability, TLS trust, bucket permissions, and the exact region are also part of the test. OpenShift AI documents extra CA configuration for endpoints using internal or self-signed certificates.

## Original proposed checks

The CSI and workbench checks below are now recorded in the [validation report](validation-report.md). The S3, RAG, and agent checks are optional follow-on work for a broader integration claim.

### 1. Select and record a supported environment

- Identify the Portworx Enterprise and Operator versions, OpenShift release and patch version, OpenShift AI version, and infrastructure type. Identify an object backend if the S3 path will be tested.
- Check the exact combination against Portworx's OpenShift support matrix before installation. 
- Confirm a Portworx license, suitable worker nodes and storage, a test namespace, and permission to install the Operator and its storage components.

**Pass evidence:** version inventory, compatibility reference, healthy Portworx and OpenShift AI components, and no observed conflict after both are running. [Portworx OpenShift compatibility](https://docs.portworx.com/portworx-enterprise/support-matrix/operator-openshift-upgrade-path) · [Certified Portworx Operator listing](https://catalog.redhat.com/en/software/containers/portworx/openstorage-operator/5ccc7736ac3db925c0348d2d)

### 2. Prove the CSI volume path

- Provision a PVC using a Portworx CSI StorageClass.
- Attach it to an OpenShift AI workbench, write a test file, restart the workbench, and confirm the same contents and PVC binding.
- If the reference architecture includes a vector database on Portworx storage, repeat a persistence check for that workload.

**Pass evidence:** StorageClass, PVC and pod details, successful read/write after restart, and application health. [Portworx StorageClass reference](https://docs.portworx.com/portworx-enterprise/reference/storageclass)

### 3. Check S3 Connection API coverage

- Identify the S3-compatible backend and record whether access is direct or managed by Portworx Object Service. If no endpoint is available, label the live S3 test untested and document what the API appears to cover from product documentation.
- If an endpoint is available, create an OpenShift AI S3 connection in the workload namespace. From a connected workbench, list and read a known HTML or Markdown document and compare its checksum with the source. Test write access only if the intended workload requires it.
- If Object Service is included, separately provision or import a test bucket, grant access with PXBucketAccess, map its generated Secret into an OpenShift AI connection, and repeat the read test. Record its Early Access status.

**Pass evidence:** redacted connection configuration, object listing and read, matching checksum, endpoint/TLS/RBAC adjustments, and a separate Portworx bucket-access result if Object Service was used. [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets)

### 4. Demonstrate ingestion into AI workloads

- Use a small, identified document set, such as the existing EDGAR HTML and Markdown fixture, so the test has known expected results.
- Run a RAG workload that ingests a known document from a Portworx CSI-backed volume, indexes it, and retrieves a passage with source identity. If Object Service was validated, its bucket can be another Portworx-managed input path. A direct external S3 read alone does not establish a Portworx data path. AutoRAG is an option where its prerequisites are available; it is not part of the current ai-dev05 setup.
- For the broader initiative's deployable-artifact criterion, extend the test to an agentic workload and record the exact connection or Secret wiring it requires.

**Pass evidence:** Portworx-backed source or storage details, source document identity and checksum, successful ingestion, indexed passage, retrieval result, and the path used by each workload. Record the agent result separately if that extension is run. AutoRAG is a **Technology Preview** feature in OpenShift AI 3.5; label its support status if it is used in customer-facing guidance.

### 5. Publish the gap analysis and reference deployment

Document the version matrix, architecture diagram, Portworx and OpenShift AI configuration, test steps, evidence, limitations, and troubleshooting. Distinguish CSI/PVC access, direct S3 Connection API access, optional Portworx Object Service mapping, and workload-specific wiring. State which paths were tested and which remain documentation-based findings.
