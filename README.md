# Portworx on OpenShift AI validation

This repository tracks [RHAIRFE-3269](https://redhat.atlassian.net/browse/RHAIRFE-3269): validating how Portworx storage connects to the OpenShift AI data layer for RAG and agentic workloads.

## Status

On ai-dev05, Portworx is running alongside OpenShift AI, and an OpenShift AI workbench read the same file from a Portworx CSI volume after pod replacement. The deployment and data-access criterion has a qualified pass; the Connection API gap analysis is documented. See the [validation report](docs/validation-report.md) for evidence and the [observed installation configuration](docs/ai-dev05-installation-reference.md) for placement, storage, and support details.

See the [research note](docs/portworx-research.md) for product findings and source links.

The [validation checklist](docs/validation-checklist.md) records pass signals. The [smoke-test runbook](docs/smoke-test-runbook.md) provides repeatable CSI steps and optional object-access checks.

## Validation scope

- Validate Portworx deployment alongside OpenShift AI and data access into an OpenShift AI workload.
- Document which storage paths the OpenShift AI Connection API covers and where additional configuration is required.

Portworx Object Service, live S3 access, RAG retrieval, and an agent application remain possible follow-on tests. They are not part of the two acceptance checks recorded in the [ticket](https://redhat.atlassian.net/browse/RHAIRFE-3269).

The reference architecture is a draft pending confirmation of the AWS permissions, supported installation procedure, and kernel interpretation before customer publication.
