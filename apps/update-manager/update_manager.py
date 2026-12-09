from PyQt6.QtWidgets import QCheckBox


from i18n import tr


def build(w):
    w.label(
        "Arch packages upgrade in one full-system transaction. Flatpak applications update separately for your account."
    )

    def checked(text):
        w.message(text or "No pending Arch updates")

    w.button("Check Arch updates", lambda: w.run(["checkupdates"], checked, accepted=(0, 2)))
    w.button(
        "Check Flatpak updates",
        lambda: w.run(
            ["flatpak", "remote-ls", "--user", "--updates", "--columns=application,version"],
            lambda s: w.message(s or "No pending Flatpak updates"),
        ),
    )
    snapshot = QCheckBox(tr("Create a read-only Btrfs root snapshot before upgrading"))
    w.box.addWidget(snapshot)

    def upgrade():
        def start():
            w.run(["pkexec", "/usr/lib/nexora/admin", "upgrade"])

        if snapshot.isChecked():
            w.run(["pkexec", "/usr/lib/nexora/admin", "snapshot"], lambda _: start())
        else:
            start()

    w.button("Upgrade Arch system", lambda: w.confirm("Download and apply a full Arch Linux upgrade?", upgrade))
    w.button(
        "Update user Flatpaks",
        lambda: w.confirm(
            "Update all Flatpak applications for this account?",
            lambda: w.run(["flatpak", "update", "--user", "-y"]),
        ),
    )
    w.button("Open recovery", lambda: w.launch("nexora", "recovery"))
