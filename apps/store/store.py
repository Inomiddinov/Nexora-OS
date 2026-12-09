from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QComboBox, QLineEdit, QListWidget, QListWidgetItem
from pathlib import Path
import re
from i18n import tr

FLATHUB = "https://dl.flathub.org/repo/flathub.flatpakrepo"


def build(w):
    source = QComboBox()
    source.addItems([tr("Arch repositories"), tr("Flathub (per user)")])
    search = QLineEdit()
    search.setPlaceholderText(tr("Search application name"))
    row = w.row()
    row.addWidget(source)
    row.addWidget(search)
    results = QListWidget()
    w.box.addWidget(results)

    def query():
        term = search.text().strip()
        if not term:
            return
        if len(term) > 100 or term.startswith("-"):
            raise ValueError("Enter an application name")
        arch = source.currentIndex() == 0
        results.clear()

        def fill(text):
            names = [n.strip() for n in text.splitlines() if re.fullmatch(r"[A-Za-z0-9@+_.-]+", n.strip())]
            for name in names[:300]:
                item = QListWidgetItem(name)
                item.setData(Qt.ItemDataRole.UserRole, arch)
                results.addItem(item)
            if not names:
                w.message("No matching applications")

        args = (
            ["pacman", "-Ssq", "--", re.escape(term)]
            if arch
            else ["flatpak", "search", "--user", "--columns=application", term]
        )
        w.run(args, fill, accepted=(0, 1) if arch else (0,))

    search.returnPressed.connect(query)
    w.button("Search", query, row)

    def change(add):
        item = results.currentItem()
        if not item:
            raise ValueError("Select an application from search results")
        name = item.text()
        arch = item.data(Qt.ItemDataRole.UserRole)
        if arch and Path("/usr/share/nexora-media").exists():
            raise ValueError("Install NEXORA before changing system packages")
        if arch:
            args = ["pkexec", "/usr/lib/nexora/admin", "install" if add else "remove", name]
        else:
            args = (
                ["flatpak", "install" if add else "uninstall", "--user", "-y"]
                + (["flathub"] if add else [])
                + [name]
            )
        prompt = tr("Install {name}?" if add else "Remove {name}?").format(name=name)
        if arch and add:
            prompt += " " + tr("This also upgrades the entire Arch system.")
        w.confirm(prompt, lambda: w.run(args))

    row = w.row()
    w.button("Install selected", lambda: change(True), row)
    w.button("Remove selected", lambda: change(False), row)
    w.button(
        "Enable Flathub for my account",
        lambda: w.confirm(
            "Add Flathub as a third-party Flatpak remote?",
            lambda: w.run(["flatpak", "remote-add", "--user", "--if-not-exists", "flathub", FLATHUB]),
        ),
    )
    w.button("Software updates", lambda: w.launch("nexora", "update-manager"))
