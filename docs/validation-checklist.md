# Portworx on OpenShift AI validation checklist

Issue: [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269)  
Status: **In progress. Portworx CSI and OpenShift AI workbench storage checks passed; object access and RAG retrieval remain open.**
Scope: Validate Portworx Enterprise CSI storage in an OpenShift AI workload, assess S3 Connection API coverage, and demonstrate a Portworx-backed RAG data path. Test Portworx Object Service if the chosen S3 scenario includes it; extend to an agentic workload for the broader initiative.

Use **Pending**, **Pass**, **Qualified pass**, **Fail**, or **Deferred** for each gate. Record the cluster, date, versions, expected result, observed result, and evidence location before changing a status. Keep credentials and full Secret contents out of evidence.

## 0. Select a supported test environment

- [x] Select a cluster intended for a Portworx installation: ai-dev05. The ai-dev02 inventory in [the research note](portworx-research.md) is background, not a Portworx test result.
- [ ] Record the selected cluster's OpenShift version and patch, infrastructure type, node count and storage, and OpenShift AI version before installation.
- [x] Create and record a disposable test namespace when installation prerequisites are met: `portworx-validation`.
- [ ] Confirm the **exact** OpenShift, Portworx Enterprise, and Portworx Operator combination against the [Portworx support matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/operator-openshift-upgrade-path). Record the matrix entry or a written support confirmation. Do not infer compatibility from the presence of an Operator catalog entry.
- [ ] Confirm the Portworx license, suitable nodes and backing storage, installation owner, and cleanup plan for the chosen cluster.
- [ ] Record OpenShift AI component health **before** installation so pre-existing failures are distinguishable from coexistence problems.
- [ ] Clarify whether the S3 scenario uses a direct external endpoint or Portworx Object Service. If an endpoint is available, record its backend, region, test bucket, TLS trust requirements, and credential source. Portworx Object Service is [Early Access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object); label its support status if it is tested.

**Pass signal:** A supported cluster with Portworx backing storage is identified, with a recorded baseline and a way to remove test resources.

**Evidence:** Version inventory, support-matrix reference, baseline component status, storage description, and S3 scope decision.

**Current status:** Partial. ai-dev05 now has three dedicated Portworx storage nodes, AWS gp3 backing devices, a trial license, and a disposable test namespace. The post-install versions and capacity are recorded in [the CSI smoke evidence](ai-dev05-csi-smoke-2026-12-10.md). Exact support-matrix compatibility, a pre-install OpenShift AI baseline, and a cleanup plan still need confirmation.

## 1. Deploy Portworx and check coexistence

- [ ] Confirm the Portworx Operator and Enterprise installation follows a supported procedure for this exact version combination. Mikhail installed the cluster; exact support-matrix compatibility is still being checked.
- [x] Verify Operator, storage components, and cluster health; record any warnings or failed pods. The StorageCluster reported Running with three Online storage nodes.
- [ ] Compare OpenShift AI components with the baseline from gate 0. Investigate any new failure before declaring coexistence.

**Pass signal:** Portworx is healthy, and the OpenShift AI components used by this test remain usable.  
**Evidence:** Redacted installation configuration, Operator and storage health, OpenShift AI health before/after, and any corrective steps.  
**Current status:** Partial. Portworx is healthy, and `default-dsc` is currently Ready. A pre-install OpenShift AI baseline was not recorded, so a before/after coexistence result cannot yet be claimed. See [the CSI smoke evidence](ai-dev05-csi-smoke-2026-12-10.md).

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

## 3. Assess S3 Connection API coverage

- [ ] Identify the S3-compatible endpoint and record whether Portworx Object Service manages access to it. A direct AWS S3 or FlashBlade connection is Connection API evidence, not evidence of Portworx-managed object access.
- [ ] If an endpoint is available, create an OpenShift AI S3 connection in the workbench namespace. List and read a known fixture from the connected workbench; compare its SHA-256 checksum with the source. Record endpoint reachability, TLS/CA settings, namespace permissions, and failures. Creating the Secret alone is not a pass.
- [ ] If Object Service is in scope, separately provision or import a test bucket and create PXBucketAccess. Record its readiness and generated Secret **key names only**. Map `endpoint` to `AWS_S3_ENDPOINT`, `bucket-id` to `AWS_S3_BUCKET`, `access-key-id` to `AWS_ACCESS_KEY_ID`, `secret-access-key` to `AWS_SECRET_ACCESS_KEY`, and `region` to `AWS_DEFAULT_REGION` where required. Use a separate OpenShift AI connection Secret and document rotation; do not edit the Portworx-managed Secret in place. Repeat the object read through that connection. See [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) and [OpenShift AI 3.4 connections](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.4/html/working_on_projects/using-connections_projects).
- [ ] If no endpoint is available, record a documentation-based coverage assessment and mark the live S3 check Deferred.

**Pass signal:** An OpenShift AI workload reads the expected object with matching bytes. Mark the Portworx Object Service result separately if that path was tested.

**Evidence:** Endpoint type, redacted connection configuration, object key and checksum, workbench result, and PXBucketAccess status if applicable.

**Current status:** Pending; backend and Object Service scope are not confirmed.

## 4. Demonstrate data access in a RAG workload

- [ ] Select a small fixture with a unique known passage; record its object key, expected text, and checksum.
- [ ] Run ingestion on OpenShift AI using a Portworx CSI-backed source volume or, if validated, an Object Service-managed bucket. If the input is direct external S3, use Portworx CSI for a data component such as the vector index and identify that component explicitly. Record **how the actual ingestion process accesses data**; do not assume the Connection API injects credentials into every job.
- [ ] Parse, index, and retrieve the fixture. Confirm that the retrieved passage contains the expected text and source identity. If the index uses Portworx CSI storage, verify that it survives a workload restart.
- [ ] If AutoRAG and its prerequisites are available, run an additional AutoRAG input/connection test. Record its product support level. If unavailable, record the gap without treating a different RAG implementation as an AutoRAG pass.

**Pass signal:** A running OpenShift AI RAG workload uses a verified Portworx-backed data component and retrieves the expected passage with provenance. A direct S3 read alone does not satisfy this Portworx result.

**Evidence:** Fixture identity, Portworx-backed volume or Object Service path, redacted workload configuration, ingestion log, indexed passage, query result, and restart result if tested.

**Current status:** Pending.

## 5. Extend to an agentic workload

- [ ] For the broader data-partner initiative, run a small agent or tool on OpenShift that uses the same Portworx-backed source or index.
- [ ] Record whether it consumes an OpenShift AI connection directly, uses the Portworx-backed volume, or needs explicit Secret wiring. Verify that it returns the known source identity or passage.

**Pass signal:** The agent can access the intended data and produce a traceable result.  
**Evidence:** Redacted wiring, invocation, observed result, and any extra configuration.  
**Current status:** Pending as a follow-on to the ticket's two listed acceptance criteria.

## 6. Close the gap analysis and reference artifact

- [ ] Classify each path separately: CSI PVC, direct S3 Connection API, optional Portworx Object Service mapping, RAG ingestion job, agent, and AI pipeline server if used. Mark each as tested, needs additional wiring, unavailable, or outside this run.
- [ ] State supported versus Early Access or Technology Preview components for the **versions tested**. Describe credential mapping, rotation, TLS, namespace scope, and persistence behavior.
- [ ] Produce a reproducible deployment pattern, test commands, architecture diagram, version inventory, pass/fail evidence, limitations, and cleanup instructions. Review Portworx-specific claims with the partner before publication.

**Pass signal:** The acceptance criteria have evidence, and readers can tell exactly which data paths the Connection API covers and which require PVCs or workload-specific wiring.  
**Evidence:** Validation report and reference deployment links.  
**Current status:** Pending.
