# Portworx storage smoke test

This kit prepares checks for the CSI volume and S3 object paths in [the validation checklist](validation-checklist.md).

## Files and expected result

- The synthetic fixture is at [fixtures/known-passage.md](../fixtures/known-passage.md). Its ID is PWX-RAG-001. A later retrieval test should find the sentence “The copper compass is stored in the north archive” and identify the source object.
- Compute the fixture's SHA-256 digest when testing. From the repository root, use `shasum -a 256 fixtures/known-passage.md` on macOS or `sha256sum fixtures/known-passage.md` on Linux.

## 1. CSI volume smoke check

After Portworx is installed and healthy, select one of its CSI StorageClasses and verify its provisioner is `pxd.portworx.com`. The [PVC template](../manifests/csi-smoke-pvc.yaml.example) has an explicit placeholder; do not let it use the default AWS EBS class. The [pod manifest](../manifests/csi-smoke-pod.yaml) mounts both that PVC and the known fixture ConfigMap. Render the pod with the test namespace's allowed `fsGroup` before applying it: the new Portworx volume may be owned by root and otherwise deny writes from OpenShift's assigned UID. Record the SCC that admits the pod.

From the repository root, in the ai-dev05 context:

```bash
export PWX_TEST_NAMESPACE=portworx-validation
export PWX_STORAGE_CLASS=REPLACE_WITH_A_PORTWORX_CLASS

test "$(oc get storageclass "$PWX_STORAGE_CLASS" -o jsonpath='{.provisioner}')" = pxd.portworx.com
oc get namespace "$PWX_TEST_NAMESPACE" >/dev/null 2>&1 || oc new-project "$PWX_TEST_NAMESPACE"

sed "s/REPLACE_WITH_PORTWORX_STORAGECLASS/$PWX_STORAGE_CLASS/" \
  manifests/csi-smoke-pvc.yaml.example > /tmp/portworx-csi-smoke-pvc.yaml

PWX_FS_GROUP=$(oc get namespace "$PWX_TEST_NAMESPACE" \
  -o jsonpath='{.metadata.annotations.openshift\.io/sa\.scc\.supplemental-groups}' | \
  cut -d/ -f1)
test -n "$PWX_FS_GROUP"
awk -v group="$PWX_FS_GROUP" '
  { print }
  /runAsNonRoot: true/ { print "    fsGroup: " group }
' manifests/csi-smoke-pod.yaml > /tmp/portworx-csi-smoke-pod.yaml

oc create configmap portworx-csi-smoke-fixture \
  --from-file=known-passage.md=fixtures/known-passage.md \
  -n "$PWX_TEST_NAMESPACE" --dry-run=client -o yaml | \
  oc apply -n "$PWX_TEST_NAMESPACE" -f -

oc apply -n "$PWX_TEST_NAMESPACE" -f /tmp/portworx-csi-smoke-pvc.yaml
oc apply -n "$PWX_TEST_NAMESPACE" -f /tmp/portworx-csi-smoke-pod.yaml
oc wait -n "$PWX_TEST_NAMESPACE" --for=condition=Ready \
  pod/portworx-csi-smoke --timeout=5m

oc get pvc portworx-csi-smoke -n "$PWX_TEST_NAMESPACE" \
  -o jsonpath='{.metadata.uid}{" "}{.status.phase}{" "}{.spec.storageClassName}{" "}{.spec.volumeName}{"\n"}'
oc get pv "$(oc get pvc portworx-csi-smoke -n "$PWX_TEST_NAMESPACE" \
  -o jsonpath='{.spec.volumeName}')" -o jsonpath='{.spec.csi.driver}{"\n"}'
oc get pod portworx-csi-smoke -n "$PWX_TEST_NAMESPACE" \
  -o jsonpath='{.metadata.uid}{"\n"}'

shasum -a 256 fixtures/known-passage.md
oc exec -n "$PWX_TEST_NAMESPACE" portworx-csi-smoke -- \
  /bin/sh -ec 'cat /fixture/known-passage.md > /data/known-passage.md; sha256sum /data/known-passage.md'
```

The PVC must be `Bound`, and the PV CSI driver must be `pxd.portworx.com`. The in-pod digest must equal the local fixture digest. If the pod is Pending, inspect its events for taint, topology, or volume-binding problems. If the write is denied, record the UID and volume permissions; do not bypass the cluster SCC to make the test pass.

Remount the same PVC in a new pod and compare again:

```bash
oc delete pod portworx-csi-smoke -n "$PWX_TEST_NAMESPACE"
oc apply -n "$PWX_TEST_NAMESPACE" -f /tmp/portworx-csi-smoke-pod.yaml
oc wait -n "$PWX_TEST_NAMESPACE" --for=condition=Ready \
  pod/portworx-csi-smoke --timeout=5m
oc get pod portworx-csi-smoke -n "$PWX_TEST_NAMESPACE" \
  -o jsonpath='{.metadata.uid}{"\n"}'
oc get pvc portworx-csi-smoke -n "$PWX_TEST_NAMESPACE" \
  -o jsonpath='{.metadata.uid}{" "}{.status.phase}{"\n"}'
oc exec -n "$PWX_TEST_NAMESPACE" portworx-csi-smoke -- \
  sha256sum /data/known-passage.md
```

The second digest must match the first and the local fixture. The pod UIDs must differ while the PVC UID remains the same. Record the PVC UID, PV name, StorageClass, pod UIDs, both digests, and any events. This proves direct CSI provisioning and persistence; it does not prove that an OpenShift AI workbench can use the StorageClass.

After recording evidence, delete the disposable resources. Check the StorageClass reclaim policy and coordinate cleanup of any retained PV with the installation owner.

```bash
oc get storageclass "$PWX_STORAGE_CLASS" -o jsonpath='{.reclaimPolicy}{"\n"}'
oc delete -n "$PWX_TEST_NAMESPACE" -f /tmp/portworx-csi-smoke-pod.yaml
oc delete -n "$PWX_TEST_NAMESPACE" -f /tmp/portworx-csi-smoke-pvc.yaml
oc delete configmap portworx-csi-smoke-fixture -n "$PWX_TEST_NAMESPACE"
```

## 2. OpenShift AI workbench storage check

Confirm Workbenches are Ready; if they are unavailable, coordinate enabling them or select another agreed OpenShift AI workload before claiming this gate. The recorded ai-dev05 test created a RHOAI `Notebook` resource directly and mounted a Portworx PVC; see [workbench evidence](ai-dev05-workbench-csi-2026-12-11.md). For a dashboard-based repeat, open the test project in the OpenShift AI dashboard and create a disposable workbench. Under **Cluster storage**, choose **Create new persistent storage**, select the same Portworx StorageClass, and choose a Standard mount path named portworx-smoke. The resulting path is `/opt/app-root/src/portworx-smoke`. The dashboard creates its own PVC. Upload the fixture in the workbench IDE, copy it to that mount, and record its SHA-256 digest. Stop and start the workbench in the dashboard; then confirm the file and digest at the same mount path. The dashboard route has not been separately tested in this validation.

Record the workbench name, mounted PVC, StorageClass, before/after checksums, and any permission issue. See [OpenShift AI 3.5 workbench storage](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/configuring-cluster-storage_projects).

## 3. S3 connection and optional Portworx object access

If the chosen environment has an S3-compatible endpoint, upload the fixture to the exact object key `portworx-validation/known-passage.md` using an approved S3 client. Record the backend and whether Portworx manages bucket access. A direct connection to AWS S3 or FlashBlade tests the OpenShift AI Connection API; it does not establish Portworx-managed object access.

Create an OpenShift AI S3 connection in the **same namespace** as the workbench and attach it through the dashboard. If Portworx Object Service is in scope, provision or import the bucket through it, grant PXBucketAccess, record `ACCESSGRANTED`, and map the generated Secret fields into a separate connection as described in [the validation checklist](validation-checklist.md). Do not edit the Portworx-managed Secret or commit credentials. See [Portworx bucket access](https://docs.portworx.com/portworx-enterprise/operations/operate-kubernetes/storage-operations/object/create-buckets) and [OpenShift AI 3.5 S3 connections](https://docs.redhat.com/en/documentation/red_hat_openshift_ai_self-managed/3.5/html/working_on_projects/using-connections_projects).

Run [the read-only object check](../scripts/check_s3_object.py) from the connected workbench. The script needs boto3 and the connection variables `AWS_S3_BUCKET`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and optionally `AWS_S3_ENDPOINT` and `AWS_DEFAULT_REGION`. Copy the script and fixture into the workbench without copying credentials into source files. Compute the fixture digest there and pass it with `--expected-sha256`.

The script requires bucket listing and object read permission. It checks that the exact key appears in a listing and that the downloaded bytes match the fixture. It prints the key and checksum, never credentials. If the workbench does not receive the connection variables, record that as a wiring gap and inspect the Notebook connection association; creating the Secret by itself is not a pass.

## 4. Continue to RAG and agent checks

The fixture access checks establish storage connectivity. To demonstrate the RAG use case, run a workload that uses a Portworx-backed source or index, then retrieve the expected sentence with its source identity. A direct S3 read alone shows Connection API coverage. The broader integration test can extend this to an agent using the same evidence. Record the actual storage and credential wiring for each workload.

Record observed results and evidence against [the validation checklist](validation-checklist.md).
