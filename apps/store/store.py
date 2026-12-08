from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QComboBox, QLineEdit, QListWidget, QListWidgetItem
from pathlib import Path
import re

FLATHUB = "https://dl.flathub.org/repo/flathub.flatpakrepo"


def build(w):
    source = QComboBox()
    source.addItems(["Arch repositories", "Flathub (per user)"])
    search = QLineEdit()
    search.setPlaceholderText("Search application name")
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
        op = "install" if add else "remove"
        if arch:
            args = ["pkexec", "/usr/lib/nexora/admin", op, name]
        else:
            args = (
                ["flatpak", "install" if add else "uninstall", "--user", "-y"]
                + (["flathub"] if add else [])
                + [name]
            )
        prompt = f"{op.capitalize()} {name}?" + (
            " This also upgrades the entire Arch system." if arch and add else ""
        )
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
