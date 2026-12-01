# Portworx storage smoke test

This kit prepares checks for the CSI volume and S3 object paths in [the validation checklist](validation-checklist.md).

## Files and expected result

- The synthetic fixture is at [fixtures/known-passage.md](../fixtures/known-passage.md). Its ID is PWX-RAG-001. A later retrieval test should find the sentence “The copper compass is stored in the north archive” and identify the source object.
- Compute the fixture's SHA-256 digest when testing. From the repository root, use `shasum -a 256 fixtures/known-passage.md` on macOS or `sha256sum fixtures/known-passage.md` on Linux.

## 1. Direct CSI API check

Once the target cluster is known, select a Portworx StorageClass and create a disposable PVC and workload in a test namespace. Choose a workload image that can write a file and calculate SHA-256 under OpenShift's assigned UID.

Mount the PVC in the workload. A StorageClass with WaitForFirstConsumer binding may not provision it until the workload is scheduled. Confirm the PVC is Bound and its StorageClass is backed by Portworx. Write the known fixture, record its checksum, restart the workload, and compare again.

Both digests must match the local fixture digest. This check proves direct CSI provisioning and persistence; it does not prove that an OpenShift AI workbench can use the StorageClass.

## 2. OpenShift AI workbench storage check

In the OpenShift AI dashboard, open the test project and create a disposable workbench. Under **Cluster storage**, choose **Create new persistent storage**, select the same Portworx StorageClass, and choose a Standard mount path named portworx-smoke. The resulting path is `/opt/app-root/src/portworx-smoke`. The dashboard creates its own PVC. Upload the fixture in the workbench IDE, copy it to that mount, and record its SHA-256 digest. Stop and start the workbench in the dashboard; then confirm the file and digest at the same mount path.

Record the workbench name, mounted PVC, StorageClass, before/after checksums, and any permission issue. See [OpenShift AI workbench storage](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/configuring-cluster-storage_projects).

## 3. Portworx object access and OpenShift AI connection

After Portworx Object Service is enabled in the chosen test environment, provision or import a test bucket and grant access through PXBucketAccess. Record `ACCESSGRANTED` and the generated Secret name. Upload the fixture to the exact object key `portworx-validation/known-passage.md` using an approved S3 client.

Create a separate OpenShift AI S3 connection in the **same namespace** as the workbench, mapping fields from the Portworx-managed Secret as described in [the validation checklist](validation-checklist.md). Do not edit the Portworx-managed Secret or commit credentials. Attach the connection to the workbench through the dashboard. See [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) and [OpenShift AI S3 connections](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects).

Run [the read-only object check](../scripts/check_s3_object.py) from the connected workbench. The script needs boto3 and the connection variables `AWS_S3_BUCKET`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and optionally `AWS_S3_ENDPOINT` and `AWS_DEFAULT_REGION`. Copy the script and fixture into the workbench without copying credentials into source files. Compute the fixture digest there and pass it with `--expected-sha256`.

The script requires bucket listing and object read permission. It checks that the exact key appears in a listing and that the downloaded bytes match the fixture. It prints the key and checksum, never credentials. If the workbench does not receive the connection variables, record that as a wiring gap and inspect the Notebook connection association; creating the Secret by itself is not a pass.

## 4. Continue to RAG and agent checks

The fixture access checks are prerequisites. The end-to-end acceptance test still needs a RAG workload to index the object and retrieve the expected sentence with its source identity. The broader integration test also needs an agent to access the same evidence. Record their actual credential wiring; a generic job might need explicit Secret references.

Record observed results and evidence against [the validation checklist](validation-checklist.md).
