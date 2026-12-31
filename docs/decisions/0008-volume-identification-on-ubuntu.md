# 0008: Volume identification on Ubuntu

Date: 2026-12-31

**Decision:** A folder's volume is found by matching its mount in `/proc/self/mountinfo` to the device links in `/dev/disk/by-uuid`. Both are only read.

**Consequences**
- No extra packages, commands or root access are needed.
- Network and in-memory filesystems have no UUID, so decision 0005 applies.
- Only mounted volumes are found at a new path. The app never mounts a drive.
- Windows needs its own `VolumeProbe`.
