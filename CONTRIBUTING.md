# Contributing

Use a disposable x86_64 Arch guest and the archive date in configs/snapshot.json. Keep Linux services, privileged helpers and desktop UI in their respective directories. Add package names only after checking the selected core/extra databases, including signature metadata. A snapshot refresh must update the archive date and both database hashes together; recheck Archinstall's disk schema, Hyprland's configuration and Archiso's boot modes.

Run make test before building. For changes involving disk writes, use only a new virtual disk and exercise the preservation cases in docs/QA.md. Record exact image digests and actual test outcomes in PROJECT_STATUS.md. Keep virtual and physical evidence distinct. Never commit credentials, build keys, installed disks or personal hardware logs.
