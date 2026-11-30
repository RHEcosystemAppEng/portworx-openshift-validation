# Portworx on OpenShift AI validation checklist

Issue: [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269)  
Status: **Planned. No Portworx deployment or end-to-end test has run.**  
Scope: Portworx Enterprise CSI volumes **and** the Portworx Object Service path to an S3-compatible backend, followed by RAG and agentic workload checks.

Use **Pending**, **Pass**, **Qualified pass**, **Fail**, or **Deferred** for each gate. Record the cluster, date, versions, expected result, observed result, and evidence location before changing a status. Keep credentials and full Secret contents out of evidence.

## 0. Select a supported test environment

- [ ] Identify a cluster intended for a Portworx installation. Record OpenShift version and patch, infrastructure type, node count and storage, OpenShift AI version, and test namespace. The ai-dev02 inventory in [the research note](portworx-research.md) is background, not a Portworx test result.
- [ ] Confirm the **exact** OpenShift, Portworx Enterprise, and Portworx Operator combination against the [Portworx support matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/operator-openshift-upgrade-path). Record the matrix entry or a written support confirmation. Do not infer compatibility from the presence of an Operator catalog entry.
- [ ] Confirm the Portworx license, suitable nodes and backing storage, installation owner, and cleanup plan for the chosen cluster.
- [ ] Record OpenShift AI component health **before** installation so pre-existing failures are distinguishable from coexistence problems.
- [ ] Identify the object backend (AWS S3 or Pure FlashBlade), endpoint, region, test bucket, TLS trust requirements, and how test credentials will be supplied. Portworx Object Service is [Early Access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object); record whether its status is acceptable for this test and for any proposed customer guidance.

**Pass signal:** A supported, usable cluster and test backend are identified, with a recorded baseline and a way to remove test resources.  
**Evidence:** Version inventory, support-matrix reference, baseline component status, backend description, and cluster-owner agreement.  
**Current status:** Pending; Mikhail is checking for a suitable cluster.

## 1. Deploy Portworx and check coexistence

- [ ] Install the selected Portworx Operator and Enterprise version on the test cluster using the supported procedure.
- [ ] Verify Operator, storage components, and cluster health; record any warnings or failed pods.
- [ ] Compare OpenShift AI components with the baseline from gate 0. Investigate any new failure before declaring coexistence.

**Pass signal:** Portworx is healthy, and the OpenShift AI components used by this test remain usable.  
**Evidence:** Redacted installation configuration, Operator and storage health, OpenShift AI health before/after, and any corrective steps.  
**Current status:** Pending.

## 2. Validate the CSI volume path

- [ ] Identify a Portworx CSI StorageClass and create a **disposable** PVC from it. Confirm that the PVC binds to a Portworx-provisioned volume.
- [ ] Mount the PVC in an OpenShift AI workbench. Write a known file and record its SHA-256 checksum.
- [ ] Restart the workbench, remount the same PVC, and confirm the file and checksum match.
- [ ] If the proposed RAG architecture puts a vector database on Portworx, separately test database restart and data persistence on its Portworx PVC.

**Pass signal:** The workbench reads the same bytes after restart, with the PVC still bound; any vector database test retains indexed data.  
**Evidence:** StorageClass provisioner, PVC and pod status, checksum before/after, restart result, and database result if applicable.  
**Connection API classification:** A PVC is attached through Kubernetes storage objects; this path does not use an S3 connection.  
**Current status:** Pending.

## 3. Validate Portworx-managed object access

- [ ] Provision or import a **test** bucket through Portworx Object Service and create PXBucketAccess for the workload namespace. Record its readiness and the generated Secret **key names only**.
- [ ] Map the bucket-access values into a **separate** OpenShift AI S3 connection Secret in the same namespace. Map `endpoint` to `AWS_S3_ENDPOINT`, `bucket-id` to `AWS_S3_BUCKET`, `access-key-id` to `AWS_ACCESS_KEY_ID`, `secret-access-key` to `AWS_SECRET_ACCESS_KEY`, and `region` to `AWS_DEFAULT_REGION` where required. Include the S3 connection protocol annotation. Document how rotation would update the derived Secret; do not edit the Portworx-managed Secret in place. See [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) and [OpenShift AI connections](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects).
- [ ] Put a small HTML or Markdown fixture in the bucket. From an OpenShift AI workbench using that connection, list the bucket, read the fixture, and compare its SHA-256 checksum with the source. Test write access only if a planned workload needs it.
- [ ] Record endpoint reachability, TLS/CA configuration, namespace permissions, and any failed check. Creating a connection Secret alone does **not** pass this gate.

**Pass signal:** Portworx grants bucket access and an OpenShift AI workload reads the expected object with matching bytes.  
**Evidence:** PXBucketAccess status, redacted key mapping, object key and checksum, workbench read result, and connection/TLS notes.  
**Current status:** Pending.

If Object Service cannot be used, test a direct S3 connection separately and label that result **Connection API coverage only**. It does not validate the Portworx-managed object path.

## 4. Demonstrate data access in a RAG workload

- [ ] Select a small fixture with a unique known passage; record its object key, expected text, and checksum.
- [ ] Run ingestion on OpenShift AI using the object path from gate 3. Record **how the actual ingestion process receives credentials**; do not assume the Connection API injects them into every job.
- [ ] Parse, index, and retrieve the fixture. Confirm that the retrieved passage contains the expected text and source identity. If the architecture uses Portworx CSI for vector storage, verify that the index survives a workload restart.
- [ ] If AutoRAG and its prerequisites are available, run an additional AutoRAG input/connection test. Record its product support level. If unavailable, record the gap without treating a different RAG implementation as an AutoRAG pass.

**Pass signal:** A running OpenShift AI RAG workload reads through the tested data path and retrieves the expected passage with provenance.  
**Evidence:** Fixture manifest, redacted workload configuration, ingestion log, vector/index observation, query and retrieved result, and restart result if tested.  
**Current status:** Pending.

## 5. Check the agentic workload path

- [ ] Run a small agent or tool on OpenShift that reads the same bucket or uses the resulting RAG index.
- [ ] Record whether it consumes the OpenShift AI connection directly or needs an explicit Secret mount/environment mapping. Verify that it returns the known source identity or passage.

**Pass signal:** The agent can access the intended data and produce a traceable result.  
**Evidence:** Redacted wiring, invocation, observed result, and any extra configuration.  
**Current status:** Pending; this also supports the broader data-partner integration criterion.

## 6. Close the gap analysis and reference artifact

- [ ] Classify each tested path separately: CSI PVC, Portworx Object Service to S3, OpenShift AI S3 Connection API, RAG ingestion job, agent, and AI pipeline server if used. Mark each as tested, needs additional wiring, unavailable, or outside this run.
- [ ] State supported versus Early Access or Technology Preview components for the **versions tested**. Describe credential mapping, rotation, TLS, namespace scope, and persistence behavior.
- [ ] Produce a reproducible deployment pattern, test commands, architecture diagram, version inventory, pass/fail evidence, limitations, and cleanup instructions. Review Portworx-specific claims with the partner before publication.

**Pass signal:** The acceptance criteria have evidence, and readers can tell exactly which data paths the Connection API covers and which require PVCs or workload-specific wiring.  
**Evidence:** Validation report and reference deployment links.  
**Current status:** Pending.
