# ai-dev05 Portworx installation reference

Observed December 14, 2026. This records the running configuration used for the [validation report](validation-report.md). The StorageCluster specification below is a redacted copy of the live resource, which can include Operator defaults.

## Environment and support check

- OpenShift 4.22.6 on AWS, with three dedicated Portworx storage nodes.
- OpenShift AI Operator `rhods-operator.3.5.5`; `default-dsc` Ready. Workbenches were initially Removed and were set to Managed before the test. The workbench result is recorded in [workbench evidence](ai-dev05-workbench-csi-2026-12-11.md).
- Portworx Operator `portworx-operator.v26.5.0`, installed from the `portworx-certified` package, `stable` channel, `certified-operators` catalog. Portworx Enterprise 3.7.2 has StorageCluster phase `Running` and Install condition `Completed`.
- The nodes run Red Hat Enterprise Linux CoreOS 9.8.20260715-1 with kernel `5.14.0-687.26.1.el9_8.x86_64`. Each has label `portworx.io/node-type=storage` and taint `node.portworx.io/px-storage=true:NoSchedule`.
- The [Portworx Enterprise 3.7.2 Kubernetes matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/supported-kubernetes-versions) lists Operator 26.5.0 or later and OpenShift 4.22, verified up to 4.22.22. Its [kernel matrix](https://docs.portworx.com/portworx-enterprise/support-matrix/supported-kernels) lists the RHEL 9.8 kernel family up to `5.14.0-687.75.1.el9_8`. The tested kernel is earlier in that family. Confirm the exact RHCOS build and this self-managed OpenShift-on-AWS installation path with Portworx before representing the combination as fully supported.

## Installation dependencies observed

Mikhail installed the Operator and configured AWS permissions and node placement. The live StorageCluster reads AWS access keys from Secret `portworx/aws-creds`, using keys `aws-key` and `aws-secret`. No credential values are recorded here. The exact IAM policy, credential lifecycle, original generated specification, and installation order have not yet been supplied for independent reproduction. The installation used a trial license; continued operation needs an appropriate license.

The `portworx` namespace contains the shared storage installation. The `portworx-validation` namespace contains the disposable OpenShift AI workbench, fixture, and PVC used to test it.

Portworx uses four gp3 devices of 50 GiB each per storage node, plus a 64 GiB gp3 system metadata device. 

## Observed StorageCluster specification

This is the live specification without status, generated metadata, or credential values. The `cosi.controller.enabled` setting was present; Portworx Object Service was not enabled or tested. 

```yaml
apiVersion: core.libopenstorage.org/v1
kind: StorageCluster
metadata:
  name: portworx
  namespace: portworx
spec:
  version: 3.7.2
  image: portworx/oci-monitor:3.7.2
  imagePullPolicy: Always
  revisionHistoryLimit: 10
  startPort: 17001
  placement:
    nodeAffinity:
      requiredDuringSchedulingIgnoredDuringExecution:
        nodeSelectorTerms:
          - matchExpressions:
              - key: px/enabled
                operator: NotIn
                values: ['false']
              - key: node-role.kubernetes.io/infra
                operator: DoesNotExist
              - key: node-role.kubernetes.io/master
                operator: DoesNotExist
              - key: node-role.kubernetes.io/control-plane
                operator: DoesNotExist
              - key: portworx.io/node-type
                operator: In
                values: ['storage']
    tolerations:
      - key: node.portworx.io/px-storage
        operator: Equal
        value: 'true'
        effect: NoSchedule
      - key: node.portworx.io/px-storageless
        operator: Equal
        value: 'true'
        effect: PreferNoSchedule
  taintBasedScheduling:
    enabled: true
  cloudStorage:
    provider: aws
    deviceSpecs:
      - type=gp3,size=50
      - type=gp3,size=50
      - type=gp3,size=50
      - type=gp3,size=50
    systemMetadataDeviceSpec: type=gp3,size=64
  env:
    - name: AWS_ACCESS_KEY_ID
      valueFrom:
        secretKeyRef:
          name: aws-creds
          key: aws-key
    - name: AWS_SECRET_ACCESS_KEY
      valueFrom:
        secretKeyRef:
          name: aws-creds
          key: aws-secret
  csi:
    enabled: true
    installSnapshotController: true
  kvdb:
    internal: true
    enableTLS: false
  stork:
    enabled: true
    args:
      webhook-controller: 'true'
  cosi:
    controller:
      enabled: true
  kubeDatastore:
    enableDynamicPools: false
  certManager:
    enabled: false
  pxfslibsUpdate:
    enabled: false
  clusterDiags:
    enabled: false
  platformAgent:
    enabled: true
  monitoring:
    telemetry:
      metricsCollector:
        enabled: true
  runtimeOptions:
    default-io-profile: '6'
  secretsProvider: k8s
  updateStrategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 1
      disruption:
        allow: true
```

The test StorageClass `px-csi-replicated` uses provisioner `pxd.portworx.com`, replication factor `2`, and `ReadWriteOnce` for the workbench PVC. The workbench needed a namespace-allowed `fsGroup` to write to its initially root-owned volume. See the [smoke-test runbook](smoke-test-runbook.md) for the PVC and persistence checks.

## Read-only checks on ai-dev05

```bash
oc get subscription portworx-certified -n portworx
oc get nodes -l portworx.io/node-type=storage
oc get storagecluster portworx -n portworx
oc get storageclass px-csi-replicated
oc get datasciencecluster default-dsc -n redhat-ods-operator
oc get pod,pvc -n portworx-validation
```

Expected: Operator CSV `portworx-operator.v26.5.0` is installed, three storage nodes are Ready, the StorageCluster is Running, `default-dsc` is Ready, and the workbench pod and PVC are Running and Bound. The [workbench evidence](ai-dev05-workbench-csi-2026-12-11.md) records the write, checksum, and pod-replacement result.

## Cleanup of the disposable workbench

After the evidence has been retained and the test owner agrees, remove the Notebook, its PVC, and the fixture ConfigMap from `portworx-validation`. Confirm that the Notebook-managed pod is gone and that the PV follows the StorageClass reclaim policy. The shared Portworx installation and storage nodes have separate ownership.

```bash
oc delete notebook portworx-workbench -n portworx-validation
oc delete pvc portworx-workbench -n portworx-validation
oc delete configmap portworx-workbench-fixture -n portworx-validation
oc get pod,pvc -n portworx-validation
```
