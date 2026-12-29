# Ostrel Libraries: central logging for 14 branches over links that drop

## Summary

Ostrel Libraries collects logs from 14 branches into one Quillwatch server at head office. Each branch has its own collector, so logs are kept when a branch link drops.

| Item | Value | Unit |
|---|---|---|
| Branches | 14 | branch libraries |
| Windows servers | 62 | servers |
| Network switches | 28 | switches |
| Searchable logs | 90 | days |
| Archived logs | 365 | days |

## Architecture

Each branch collector gathers logs locally and forwards them to one central server over TCP 8443.

```mermaid
flowchart LR
  sources["Branch servers and switches"] -->|logs| collector["Branch collector<br/>stores logs when the link drops"]
  collector -->|TCP 8443| central["Central server<br/>8 CPU cores, 32 GB memory"]
  central -->|backup| nas["Head office NAS<br/>nightly database backup"]
```

### Components

| Component | Role | Specification | Location |
|---|---|---|---|
| Central server | Stores and searches logs | 8 CPU cores, Windows Server 2022 | Head office server room |
| Collector | Gathers and forwards logs | One per branch | Every branch |

### High availability and disaster recovery

There is no standby server. The database is backed up every night to the head office NAS.

### Network placement and ports

Collectors reach the central server on TCP 8443, which is the product's default port.

### Authentication and data flow

Collectors read Windows event logs with a read-only service account.

## Starting point and requirements

Each server kept its own logs for 7 days, and the auditor asked for 365 days.

## Sizing

One central server handles all 14 branches.

### Hardware

The server has 32 GB of memory and 2 TB of disk.

## Decisions and configuration

Unreliable branch links and the auditor's retention period shaped the two main decisions. A collector was placed in each branch because of the links.

| Decision | Chosen | Why |
|---|---|---|
| Collector placement | One collector in each branch, instead of sending logs directly to head office | Branch links drop during the day, and a collector stores logs until the link returns |
| Retention | Searchable for 90 days, archived for 365 days | The auditor asked for 365 days |

## Rollout

Collectors were installed at head office first, then at two pilot branches, then at the remaining branches.

## Problems met and how they were solved

Logs from Millgate carried times one hour behind head office, and logs from Fernside stopped arriving every afternoon. The cause at Millgate is known; the cause at Fernside is suspected.

| Problem | Cause | Fix |
|---|---|---|
| Millgate logs carried times one hour behind head office | The Millgate collector was set to UTC while the central server used local time | The collector time zone was changed to match the central server |
| Fernside logs stopped arriving every afternoon | Possibly the branch firewall closing idle connections; the firewall log was not available | The collector keep-alive was set to 60 seconds |

## Where this design fits

One collector per site suits sites whose links drop, because the collector stores logs until the link returns.

Set every collector to the same time zone as the central server before it sends logs, because a collector stamps each log with its own system time zone.

## Related documents

| Document | Covers |
|---|---|
| Quillwatch documentation, collectors page | Default port and time stamps |

## Sources

| Source | Covers |
|---|---|
| Implementation report | Architecture, sizing, decisions and rollout |
| Support tickets | Both problems, their causes and fixes |
