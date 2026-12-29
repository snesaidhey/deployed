# [Customer or masked descriptor]: [what was built, in one line]

<!-- Fixed structure. Use these headings in this order, with this exact wording, and leave out any part with nothing in it. check_draft.py fails a draft that renames or reorders one.
Every paragraph carries at least one fact from the fact sheet. Every part opens with a lede. Parts and slots with nothing in them are left out. Sentences around it may explain why, give context or link facts. -->

## Summary

<!-- The first page with Architecture; it is handed over on its own, so it may repeat figures from the body.
Table: Item | Value | Unit. Customer type and size, products, three to six scale figures, the problem in one sentence, the outcome in one sentence. -->

## Architecture

<!-- A lede, then the Mermaid diagram. The diagram shows roles and flows; specifications live in the component table, not in both. -->

### Components

<!-- Table: Component | Role | Specification | Location. -->

### High availability and disaster recovery

<!-- Standby, failover, DR site, database replication, backup. Or "Not part of this deployment" with its source. -->

### Network placement and ports

<!-- Where each component sits (sites, DMZ, segments), links between them, ports and protocols. -->

### Authentication and data flow

<!-- How users and services authenticate (service accounts, LDAPS, SSO, MFA), and the path data takes from source to storage. -->

## Starting point and requirements

<!-- What existed before, what had to change and why, constraints (network, regulation, staffing). Table: Requirement | Why | Constraint. -->

## Sizing

### Hardware

<!-- What each server runs on. -->

### Load basis

<!-- The load figures the hardware was derived from, measured or estimated, and how. Full level only. -->

## Decisions and configuration

<!-- Table: Decision | Options considered | Chosen | Why. A long list (alert profiles, reports) is cut to the items that explain a decision; the full list goes to an appendix or Related documents. -->

## Rollout

<!-- The order the work was done in and what each stage settled. No dates and no names. -->

## Problems met and how they were solved

<!-- Table: Problem | Cause | Fix. Written as what the environment required, never as someone's mistake.
"Logs from one branch showed the wrong hour until its collector used the same time zone as the central server", not "the engineer set the wrong time zone". -->

## Running it

<!-- Full level. Table: Task | How often | Effort | Who. -->

## Results

<!-- Full level. Table: Measure | Before | After | Unit | How measured. No result without a before value and a unit. -->

## Where this design fits

<!-- Table: Fits when | Does not fit when. -->

## Related documents

<!-- Table: Document | Link. Product documentation and in-scope material (HLD, LLD, sizing sheet, hardening guide). -->

## Sources

<!-- Source | Covers. Sources only: whether the document is ready for prospects goes on the reviewer sheet, never here. Optional "Built by" line crediting the implementation engineer. -->
