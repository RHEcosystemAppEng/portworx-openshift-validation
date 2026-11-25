# Portworx and OpenShift AI data layer: research and validation outline

Research date: November 24, 2026

Primary issue: [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269)

## Purpose and status

The issue asks for a validated, published reference architecture showing how Portworx storage connects to the OpenShift AI data layer for RAG and agentic workloads. Its two acceptance criteria are a clean deployment alongside OpenShift AI with end-to-end data access, and a gap analysis of Connection API coverage.

The broader data partner initiative also calls for a validation report with pass/fail evidence and a deployable reference pattern tested with both a RAG application and an agentic workload. This document records **research and a proposed test plan**, not a completed Portworx validation. No Portworx cluster result is claimed here.

## Initial ai-dev02 inventory (November 25, 2026)

Read-only OpenShift checks found OpenShift 4.21.16 and the OpenShift AI Operator 3.5.2. The only StorageClasses were gp2-csi and gp3-csi, both provisioned by AWS EBS. No Portworx namespace, installed Operator, or Portworx CRDs were found. The certified Operator catalog offered portworx-certified, stable channel, with Portworx Operator 26.5.0.

The OpenShift AI DataScienceCluster was NotReady because AI Gateway had no ready deployment. Its workbench, Ray, and AI pipelines components reported ready; OGX was configured as removed. These are baseline observations made before a Portworx installation, so they are not evidence of a Portworx conflict.

The [Portworx compatibility matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/operator-openshift-upgrade-path) lists OpenShift 4.21.42 for Portworx Enterprise 3.7.2 and Operator 26.5.0 or later. The supported Portworx version for ai-dev02's OpenShift 4.21.16 must be confirmed before deployment. This validation also requires an installed Portworx cluster and confirmation of its license, backing storage, and object backend.

## Main finding: two storage paths

**Persistent volumes.** Portworx Enterprise supplies Kubernetes volumes through its CSI driver and StorageClasses. OpenShift AI can attach cluster storage to a workbench. This path uses a StorageClass and PVC; the Connection API is not the interface for attaching a volume. A suitable test is a Portworx-backed workbench PVC, followed by a write, workbench restart, and read. A vector database PVC can be tested separately if it is part of the chosen RAG architecture. [Portworx StorageClass reference](https://docs.portworx.com/portworx-enterprise/reference/storageclass) · [OpenShift AI cluster storage](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/configuring-cluster-storage_projects)

**Object data.** Portworx Object Service provisions or imports access to a bucket backed by **AWS S3 or Pure FlashBlade**. Portworx documentation says it does not provide a native object store. The service creates a bucket-access Secret for applications; the application uses the backend endpoint and credentials to access objects. Portworx labels Object Service **Early Access** and says it should not be used in production. [Portworx Object Service](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object) · [Portworx reference architecture](https://docs.portworx.com/ra-portworx-red-hat-openshift-bare-metal.pdf) · [Application bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/application-setup)

These paths can be combined in one example: Portworx CSI backs a workbench or vector database volume, while an S3-compatible backend holds source documents. Portworx Object Service manages bucket access, and OpenShift AI reads those documents through an S3 connection. This is a proposed architecture that still requires a live test.

## What the OpenShift AI Connection API covers

OpenShift AI 3.5 documents a built-in S3 connection type. Connections are project-scoped Kubernetes Secrets annotated with **opendatahub.io/connection-type-protocol: s3**. The documented consumer types are Notebook/workbench, InferenceService, and LLMInferenceService. AutoRAG's configuration flow can select an S3 connection for input documents. An S3 connection stores the endpoint, bucket, access key, secret key, and optionally region. Creating the Secret alone does not prove the endpoint and credentials work: the Secret webhook is advisory, and failures can appear when the workload runs. The dashboard's optional connection verification feature is Technology Preview. [Connection API and S3 Secret schema](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects) · [AutoRAG setup](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_with_autorag/creating-autorag-optimization-run_autorag)

**Likely coverage:** An existing S3-compatible AWS S3 or FlashBlade endpoint should be representable using the built-in S3 connection type. This is an inference from the documented protocol and fields, not a Portworx compatibility result. A live workbench read and a RAG ingestion test must confirm it.

**Credential mapping gap:** A Portworx PXBucketAccess Secret exposes keys including **endpoint**, **bucket-id**, **access-key-id**, **secret-access-key**, and **region**. The OpenShift AI S3 connection schema expects **AWS_S3_ENDPOINT**, **AWS_S3_BUCKET**, **AWS_ACCESS_KEY_ID**, **AWS_SECRET_ACCESS_KEY**, and optionally **AWS_DEFAULT_REGION**, plus its protocol annotation. The reference deployment should create a separate OpenShift AI connection Secret by mapping those values, then document how updates or rotation are handled. Editing a Portworx-managed Secret in place should not be the default pattern. [Portworx bucket-access Secret](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) · [OpenShift AI S3 Secret schema](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects)

**Other workload gap:** The Connection API documentation lists specific consumers; it does not establish automatic credential injection into every RAG or agent framework. A custom ingestion job or agent may need an explicit Secret reference and S3 client configuration. The OpenShift AI pipeline server also asks for its own S3 object-storage settings. Test and document each actual consumer instead of treating creation of one connection as end-to-end integration. [Connection API scope](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects) · [Pipeline server setup](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_with_ai_pipelines/managing-ai-pipelines_ai-pipelines)

Connection Secrets are namespace-scoped. Endpoint reachability, TLS trust, bucket permissions, and the exact region are also part of the test. OpenShift AI documents extra CA configuration for endpoints using internal or self-signed certificates. [Connection API namespace isolation](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects) · [S3 certificate guidance](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_with_data_in_an_s3-compatible_object_store/accessing-s3-compatible-object-storage-with-self-signed-certificates_s3)

## Proposed validation

### 1. Select and record a supported environment

- Identify the Portworx Enterprise and Operator versions, OpenShift release and patch version, OpenShift AI version, infrastructure type, and object backend.
- Check the exact combination against Portworx's OpenShift support matrix before installation. The previous Airbyte cluster's version record is not evidence of Portworx compatibility.
- Confirm a Portworx license, suitable worker nodes and storage, a test namespace, and permission to install the Operator and its storage components.

**Pass evidence:** version inventory, compatibility reference, healthy Portworx and OpenShift AI components, and no observed conflict after both are running. [Portworx OpenShift compatibility](https://docs.portworx.com/portworx-enterprise/support-matrix/operator-openshift-upgrade-path) · [Certified Portworx Operator listing](https://catalog.redhat.com/en/software/containers/portworx/openstorage-operator/5ccc7736ac3db925c0348d2d)

### 2. Prove the CSI volume path

- Provision a PVC using a Portworx CSI StorageClass.
- Attach it to an OpenShift AI workbench, write a test file, restart the workbench, and confirm the same contents and PVC binding.
- If the reference architecture includes a vector database on Portworx storage, repeat a persistence check for that workload.

**Pass evidence:** StorageClass, PVC and pod details, successful read/write after restart, and application health. [Portworx StorageClass reference](https://docs.portworx.com/portworx-enterprise/reference/storageclass) · [OpenShift AI cluster storage](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/configuring-cluster-storage_projects)

### 3. Prove the object data path

- Provision or import a small AWS S3 or FlashBlade test bucket through Portworx Object Service and grant access with PXBucketAccess.
- Record the generated Secret's key names without recording secret values. Create an OpenShift AI S3 connection in the workload namespace using the mapped values.
- From an OpenShift AI workbench, list the objects and read one known HTML or Markdown document. Compare its checksum to the uploaded fixture. Test write access only if the intended workload requires it.

**Pass evidence:** bucket-access status, redacted connection configuration, successful object listing and read, matching checksum, and any endpoint/TLS/RBAC adjustments. [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) · [OpenShift AI S3 connection](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects)

### 4. Demonstrate ingestion into AI workloads

- Use a small, identified document set, such as the existing EDGAR HTML and Markdown fixture, so the test has known expected results.
- Run a RAG workload that reads the bucket, indexes the documents, and retrieves a known passage with source identity. AutoRAG is an option where its pipeline server, OGX, models, and vector database prerequisites are available.
- For the broader initiative's deployable-artifact criterion, run an agentic workload that reads or retrieves the same source and record the exact connection or Secret wiring it requires.

**Pass evidence:** source object key and checksum, successful ingestion, indexed record or passage, retrieval result, agent result, and the connection path used by each workload. AutoRAG is a **Technology Preview** feature in OpenShift AI 3.5; label its support status if it is used in customer-facing guidance. [AutoRAG setup](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_with_autorag/creating-autorag-optimization-run_autorag) · [AutoRAG feature status](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/release_notes/technology-preview-features_relnotes)

### 5. Publish the gap analysis and reference deployment

Document the version matrix, architecture diagram, Portworx and OpenShift AI configuration, credential mapping, test steps, evidence, limitations, and troubleshooting. Identify which paths use a standard Connection API S3 Secret, which use a PVC, and which require workload-specific wiring. Label Early Access or Technology Preview components and obtain the relevant partner/product review before calling the result customer-ready.

## Open decisions before cluster work

1. Which object backend is in scope: AWS S3, Pure FlashBlade, or both?
2. Is the Early Access Portworx Object Service required, or should a direct S3 connection also be tested as a separately labeled path?
3. Which OpenShift cluster and compatible version combination will host the validation?
4. Which RAG application and agentic workload will serve as the acceptance demonstrations?
5. Who owns project-scoped bucket credentials, rotation, network access, and any custom CA?
6. What review is required before publishing a reference architecture that includes Early Access or Technology Preview components?
