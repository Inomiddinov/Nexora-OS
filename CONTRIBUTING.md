# Contributing to NEXORA OS

You can contribute without installing NEXORA. Documentation, translation and test design work directly from a fork.

1. Pick an open [good first issue](https://github.com/Inomiddinov/Nexora-OS/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) or [help wanted task](https://github.com/Inomiddinov/Nexora-OS/labels/help%20wanted). Check recent comments and linked PRs. Comment with your plan to avoid duplicate work.
2. Fork the repository. For Markdown edits, use GitHub’s edit button and preview the diff. For local work, replace YOUR-USERNAME below.

```sh
git clone https://github.com/YOUR-USERNAME/Nexora-OS.git
cd Nexora-OS
git switch -c docs/my-change
```

3. Keep one topic per branch. Preview Markdown and check links. For translations, compare against [the English guide](docs/INSTALL.en.md), keeping commands and safety warnings intact. For code, run `make test` in an isolated Arch guest. See [build instructions](docs/BUILD.md).
4. Commit the intended files and push your branch with `git push -u origin HEAD`. Open a pull request against `Inomiddinov/Nexora-OS:master`. Include the issue number, what changed, checks run and anything you could not verify. Drafts and questions are welcome.

**O‘zbekcha.** Ochiq vazifani tanlab, izohda rejangizni yozing. Hujjatlarni GitHub orqali tahrirlash uchun tizimni o‘rnatish shart emas. PR’da vazifa raqami va tekshiruv natijalarini ko‘rsating. [O‘zbekcha qo‘llanma](docs/INSTALL.uz.md).

## Build and test safety

Use a disposable x86_64 Arch guest and the archive date in configs/snapshot.json. Keep Linux services, privileged helpers and desktop UI in their respective directories. Add package names only after checking the selected core/extra databases, including signature metadata. A snapshot refresh must update the archive date and both database hashes together; recheck Archinstall's disk schema, Hyprland's configuration and Archiso's boot modes.

Run make test before building. For changes involving disk writes, use only a new virtual disk and exercise the preservation cases in docs/QA.md. Record exact image digests and actual test outcomes in PROJECT_STATUS.md. Keep virtual and physical evidence distinct. Never commit credentials, build keys, installed disks or personal hardware logs.

See [QA scenarios](docs/QA.md) and [current limitations](PROJECT_STATUS.md). Use fresh virtual disks only, never a host disk. Report failed checks as failures. Redact usernames, serial numbers, network identifiers and paths before sharing evidence.
