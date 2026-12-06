# Feature backlog

> Token-light backlog. Full text for every item (including all shipped ones) is in
> [`docs/archive/legacy/FEATURES_BACKLOG.full.md`](docs/archive/legacy/FEATURES_BACKLOG.full.md).
> New work gets an id here first, then code.

## Version numbering

| Change | Pattern | Example |
|---|---|---|
| Bugfix | `2.9.X` | 2.9.1, 2.9.2, ... |
| New feature | `2.X.0` | 2.10.0, 2.11.0, ... |
| Global change | `X.0.0` | 3.0.0 |

## Status

| ID | Title | Status |
|---|---|---|
| F1 | About dialog | ✅ v1.5.0 |
| F2 | Keyring storage | ✅ v2.0.0 |
| B1 | Snapshots management | ✅ v2.6.x |
| B1a | Snapshot rollback | ✅ v2.10.0 |
| B2 | VM config editor / hotplug | ✅ v2.8.x |
| B3 | Bulk VM actions | ✅ v2.10.0 |
| B4 | Storage operations | ✅ v2.8.x; CRUD v2.13.0 |
| B5 | HA management | ✅ v2.9.x |
| B6 | User management | ✅ v2.8.x |
| B7 | Node network config | ✅ v2.9.x |
| B8 | Backup jobs | ✅ v2.8.0 |
| B9 | VNC console | ✅ v2.9.x |
| B10 | Replication | open (low priority) |
| B11 | Metrics history | ✅ v2.13.0 |
| B12 | Cluster operations | ✅ v2.9.x |
| B12a | Add node to cluster | ✅ v2.13.0 |
| B12b | Create cluster | ✅ v2.13.0 |
| B13 | Download from URL | ✅ v2.9.x |
| B14 | Global search | ✅ |
| B16 | Server/cluster groups | ✅ v2.10.0 |
| B17 | Backup + PBS | ✅ v2.12.0 |
| B18 | Tree logic | partial (follow-ups) |
| B19 | Tree notes | ✅ v2.10 |
| B20 | Tree redesign (flat + modes) | ✅ v2.11 |
| B21 | Cross-cluster move | ⏸ on hold |
| B22 | Maintenance mode | planned |
| B23 | UI parity with PVE | planned |
| B24 | Fleet Health | ✅ v3.0.0 |
| B25 | Connection profiles | planned |
| B26 | Storage edit on detail page | planned |
| UX/UI | Consolidation 3.1.0 | ✅ v3.1.0 |
| B27 | Brand kit, rounded surfaces, release workflow | implemented (platform CI pending) |

## Open items

### B10. Replication (low priority)
ZFS replication between nodes: `GET/POST/DELETE /nodes/{node}/replication`,
replication status, create/delete jobs.

### B18. Tree logic (follow-ups open)
- Two nesting models: in a cluster, VMs sit at cluster level; standalone hosts
  keep VMs under the node.
- Expand `name (@cluster)` into the per-node list (same name, different content).
- Flat tree and Hosts/Storages modes shipped in B20.

### B21. Cross-cluster move — ON HOLD (milestone M3)
Move VM/CT between independent clusters through the UI. Only GUI path without a
server (PDM does it as a server+web product). Downtime-minimizing path:
`zfs send/receive` over SSH; intra-cluster `pvesr` does not cross clusters.

### B22. Maintenance mode — plan (milestone M5)
Node maintenance (no native PVE API — the client orchestrates):
- Live-migrate running VMs to targets picked by load from `/cluster/resources`;
  HA resources via `POST /cluster/ha/resources/{sid}/relocate`.
- Mark the node "maintenance" in the tree; warn/block new VM starts in the UI.
- Per-task progress and a "what moved where" report; exit unmarks (optional return).

### B23. UI parity with official PVE — plan (milestone M11)
Goal: stop going back to the official UI. Sub-milestones: M11a tags/notes/
services/updates badge; M11b xterm CT + syslog; M11c hardware editor + node disks.
1. Full VM/CT hardware editor (cpu/mem/disk/netX/usb/pci, boot order, limits).
2. Node disks: list, S.M.A.R.T., wipe/initialize.
3. VM tags: edit + tree/search filters.
4. CT xterm console (WS bridge already exists).
5. Node syslog viewer with follow.
6. VM/CT description (notes) editing.
7. Updates read-only badge (no automatic install, by design).
8. Service restart/stop/start actions (currently view-only).

### B25. Connection profiles — plan (milestone M10 / Platform)
Scenario: several sites/organizations over different VPNs, one active at a time.
- Profile directory in `config.sqlite` (name + order).
- Profile field on cluster config; "(all)" profile = current behavior.
- Active-profile switch in the UI, restore last on launch.
- Clusters outside the active profile are hidden and sleep (no reconnect/workers).
- Export/import profiles is out of scope for the minimal version.

### B26. Storage editing on the detail page
CRUD formally exists (B4: tree context menu → `StorageConfigDialog`, 9 plugins via
`/storage`) but the storage detail page is read-only and the action is not surfaced.
Goal: edit from the detail page like VMs, with the full plugin parameter set and
real validation.
