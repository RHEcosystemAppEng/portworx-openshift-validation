# Portworx on OpenShift AI validation

This repository tracks [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269): validating how Portworx storage connects to the OpenShift AI data layer for RAG and agentic workloads.

## Status

Research and environment discovery are in progress. No Portworx deployment or end-to-end data access test has been completed yet. The read-only ai-dev02 inventory found OpenShift AI but no Portworx installation.

See the [research and validation outline](docs/portworx-research.md) for product findings, source links, a proposed test plan, and open decisions.

## Validation scope

- Prove a Portworx CSI volume works with an OpenShift AI workload.
- Test bucket access through Portworx Object Service and an OpenShift AI S3 connection.
- Demonstrate data ingestion and retrieval in a RAG workload, then test the resulting deployment pattern with an agentic workload.
- Document Connection API coverage, additional configuration, version compatibility, and any blockers.

The intended output is a versioned validation report and a customer-usable reference deployment. Observations and claims will be added as tests run.
