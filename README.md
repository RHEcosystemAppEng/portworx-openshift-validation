# Portworx on OpenShift AI validation

This repository tracks [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269): validating how Portworx storage connects to the OpenShift AI data layer for RAG and agentic workloads.

## Status

ai-dev05 is selected for initial testing, and three dedicated Portworx nodes are pending. No Portworx deployment or end-to-end data access test has been completed yet.

See the [research and validation outline](docs/portworx-research.md) for product findings, source links, a proposed test plan, and open decisions.

The [validation checklist](docs/validation-checklist.md) defines pass signals. The [smoke-test runbook](docs/smoke-test-runbook.md) describes the CSI and object access checks and links the synthetic fixture, CSI manifests, and object-read script. These files are preparation; they do not claim a completed Portworx test.

## Validation scope

- Prove a Portworx CSI volume works with an OpenShift AI workload and supports a RAG data path.
- Check whether the OpenShift AI S3 Connection API works with the selected object-storage endpoint, and record whether Portworx manages that access.
- If Portworx Object Service is part of the chosen setup, test its bucket access and credential mapping as a separate path.
- Demonstrate RAG ingestion and retrieval, then extend the pattern to an agentic workload where the broader initiative requires it.
- Document Connection API coverage, additional configuration, version compatibility, and any blockers.

The ticket does not name an object-storage backend or require Portworx Object Service. A direct connection to AWS S3 shows Connection API coverage; it does not by itself validate Portworx-managed object access.

The intended output is a versioned validation report and a customer-usable reference deployment. Observations and claims will be added as tests run.
