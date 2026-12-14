# Portworx on OpenShift AI validation checklist

Issue: [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269)  
Status: **Ticket acceptance checks documented: deployment/data access qualified pass; Connection API gap analysis complete. Publication review remains.**
Scope: Validate Portworx Enterprise storage access in an OpenShift AI workload and assess Connection API coverage. The live checks in section 3 and the RAG and agent checks in sections 4–5 are optional follow-on work. See the [validation report](validation-report.md).

Use **Pending**, **Pass**, **Qualified pass**, **Fail**, or **Deferred** for each gate. Record the cluster, date, versions, expected result, observed result, and evidence location before changing a status. Keep credentials and full Secret contents out of evidence.

## 0. Select a supported test environment

- [x] Select a cluster intended for a Portworx installation: ai-dev05. The ai-dev02 inventory in [the research note](portworx-research.md) is background, not a Portworx test result.
- [x] Record the selected cluster's OpenShift version and patch, infrastructure type, node count and storage, and OpenShift AI version. The available inventory was captured after installation.
- [x] Create and record a disposable test namespace when installation prerequisites are met: `portworx-validation`.
- [x] Compare OpenShift 4.22.6, Portworx Enterprise 3.7.2, and Operator 26.5.0 with the [Portworx Kubernetes support matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/supported-kubernetes-versions). The matrix lists OpenShift 4.22, verified up to 4.22.22.
- [ ] Confirm the exact RHCOS 9.8 kernel and self-managed OpenShift-on-AWS installation path with Portworx. See the [installation reference](ai-dev05-installation-reference.md).
- [x] Record the trial license, dedicated nodes, AWS gp3 backing storage, and installation owner. Confirm cleanup with the owner before removing shared components.
- [x] Record the missing pre-install OpenShift AI baseline as a limitation of the coexistence result.
- [x] Record that this test used the CSI path and did not select an S3 backend or enable Portworx Object Service. Object Service is [Early Access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object).

**Pass signal:** A supported cluster with Portworx backing storage is identified, with a recorded baseline and a way to remove test resources.

**Evidence:** Version inventory, support-matrix reference, baseline component status, storage description, and S3 scope decision.

**Current status:** Environment recorded in the [installation reference](ai-dev05-installation-reference.md). The published matrix includes the observed OpenShift, Enterprise, and Operator versions. The RHEL 9.8 kernel family covers the observed kernel version, but exact RHCOS support and the self-managed AWS installation procedure need confirmation. No pre-install OpenShift AI baseline was captured; see [the CSI smoke evidence](ai-dev05-csi-smoke-2026-12-10.md).

## 1. Deploy Portworx and check coexistence

- [ ] Confirm the Portworx Operator and Enterprise installation follows a supported procedure for self-managed OpenShift on AWS. Mikhail installed the cluster; the [live specification](ai-dev05-installation-reference.md) is captured, while the exact IAM policy and original installation sequence still need review.
- [x] Verify Operator, storage components, and cluster health; record any warnings or failed pods. The StorageCluster reported Running with three Online storage nodes.
- [x] Verify concurrent OpenShift AI and Portworx health during the workbench test; qualify the result because no pre-install baseline was captured.

**Pass signal:** Portworx is healthy, and the OpenShift AI components used by this test remain usable.  
**Evidence:** Redacted installation configuration, Operator and storage health, OpenShift AI health before/after, and any corrective steps.  
**Current status:** Qualified pass. Portworx and OpenShift AI were both healthy during the workbench test, and the workbench accessed Portworx storage. AWS permissions and placement rules needed configuration during installation. No pre-install OpenShift AI baseline was recorded, so this is an observed concurrent-health result. See [the validation report](validation-report.md).

## 2. Validate the CSI volume path

- [x] Provision a disposable Portworx CSI PVC in a generic pod, write a known fixture with an allowed `fsGroup`, and verify its checksum after pod replacement. See [the CSI smoke evidence](ai-dev05-csi-smoke-2026-12-10.md).
- [x] Identify a Portworx CSI StorageClass. In OpenShift AI, create **disposable** cluster storage with that class and attach it to a workbench. Confirm the resulting PVC binds to a Portworx-provisioned volume. A RHOAI `Notebook` used `px-csi-replicated`; see [workbench evidence](ai-dev05-workbench-csi-2026-12-11.md).
- [x] Write a known file on the workbench mount and record its SHA-256 checksum.
- [x] Restart the workbench, remount the same PVC, and confirm the file and checksum match.
- [ ] If the proposed RAG architecture puts a vector database on Portworx, separately test database restart and data persistence on its Portworx PVC.

**Pass signal:** The workbench reads the same bytes after restart, with the PVC still bound; any vector database test retains indexed data.  
**Evidence:** StorageClass provisioner, PVC and pod status, checksum before/after, restart result, and database result if applicable.  
**Connection API classification:** A PVC is attached through Kubernetes storage objects; this path does not use an S3 connection.  
**Current status:** Pass for the OpenShift AI workbench CSI path. The RHOAI Notebook ran under `restricted-v2`, wrote to a Portworx PVC, and read the same bytes after its pod was replaced. See [workbench evidence](ai-dev05-workbench-csi-2026-12-11.md). Vector database persistence remains conditional on the RAG design.

## 3. Assess S3 Connection API coverage (documentation complete; live test optional)

- [x] Classify the tested CSI/PVC path, documented direct S3 connection path, optional Portworx Object Service mapping, and custom workload wiring in the [validation report](validation-report.md).
- [ ] If an endpoint is available, create an OpenShift AI S3 connection in the workbench namespace. List and read a known fixture from the connected workbench; compare its SHA-256 checksum with the source. Record endpoint reachability, TLS/CA settings, namespace permissions, and failures. Creating the Secret alone is not a pass.
- [ ] If Object Service is later in scope, separately provision or import a test bucket and create PXBucketAccess. Record its readiness and generated Secret **key names only**. Map `endpoint` to `AWS_S3_ENDPOINT`, `bucket-id` to `AWS_S3_BUCKET`, `access-key-id` to `AWS_ACCESS_KEY_ID`, `secret-access-key` to `AWS_SECRET_ACCESS_KEY`, and `region` to `AWS_DEFAULT_REGION` where required. Use a separate OpenShift AI connection Secret and document rotation; do not edit the Portworx-managed Secret in place. Repeat the object read through that connection. See [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) and [OpenShift AI 3.5 connections](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects).

**Ticket pass signal:** The gap analysis identifies which paths use the Connection API and which require CSI/PVC or explicit Secret wiring. A live object read is needed to claim S3 integration with a specific endpoint. Mark the Portworx Object Service result separately if that path is later tested.

**Evidence:** Endpoint type, redacted connection configuration, object key and checksum, workbench result, and PXBucketAccess status if applicable.

**Current status:** Documentation-based gap analysis complete in the [validation report](validation-report.md). Live S3 and Portworx Object Service checks are deferred; neither path was used for the completed workbench test.

## 4. Optional: Demonstrate data access in a RAG workload

- [ ] Select a small fixture with a unique known passage; record its object key, expected text, and checksum.
- [ ] Run ingestion on OpenShift AI using a Portworx CSI-backed source volume or, if validated, an Object Service-managed bucket. If the input is direct external S3, use Portworx CSI for a data component such as the vector index and identify that component explicitly. Record **how the actual ingestion process accesses data**; do not assume the Connection API injects credentials into every job.
- [ ] Parse, index, and retrieve the fixture. Confirm that the retrieved passage contains the expected text and source identity. If the index uses Portworx CSI storage, verify that it survives a workload restart.
- [ ] If AutoRAG and its prerequisites are available, run an additional AutoRAG input/connection test. Record its product support level. If unavailable, record the gap without treating a different RAG implementation as an AutoRAG pass.

**Pass signal:** A running OpenShift AI RAG workload uses a verified Portworx-backed data component and retrieves the expected passage with provenance. A direct S3 read alone does not satisfy this Portworx result.

**Evidence:** Fixture identity, Portworx-backed volume or Object Service path, redacted workload configuration, ingestion log, indexed passage, query result, and restart result if tested.

**Current status:** Not tested. The ticket's data-access criterion was demonstrated by the OpenShift AI workbench; retrieval would be a separate RAG application claim.

## 5. Optional: Extend to an agentic workload

- [ ] For the broader data-partner initiative, run a small agent or tool on OpenShift that uses the same Portworx-backed source or index.
- [ ] Record whether it consumes an OpenShift AI connection directly, uses the Portworx-backed volume, or needs explicit Secret wiring. Verify that it returns the known source identity or passage.

**Pass signal:** The agent can access the intended data and produce a traceable result.  
**Evidence:** Redacted wiring, invocation, observed result, and any extra configuration.  
**Current status:** Not tested; follow-on to the ticket's two listed acceptance criteria.

## 6. Close the gap analysis and reference artifact

- [x] Classify each path separately: CSI PVC, direct S3 Connection API, optional Portworx Object Service mapping, RAG ingestion job, and agent. Mark each as tested, documented, or untested.
- [x] Record the tested versions, Portworx Object Service Early Access status, optional credential mapping, and workbench PVC persistence behavior. Platform support and installation details still need partner review before publication.
- [x] Draft the [installation reference](ai-dev05-installation-reference.md), test commands, architecture path, version inventory, evidence, and limitations.
- [ ] Confirm the AWS permissions, supported installation procedure, licensing and cleanup details with Mikhail and Portworx; then review and publish the customer-facing reference.

**Pass signal:** The acceptance criteria have evidence, and readers can tell exactly which data paths the Connection API covers and which require PVCs or workload-specific wiring.  
**Evidence:** Validation report and reference deployment links.  
**Current status:** Draft [validation report](validation-report.md) and [installation reference](ai-dev05-installation-reference.md) complete. The recorded StorageCluster specification has not been independently reapplied; partner/platform review and publication remain.
