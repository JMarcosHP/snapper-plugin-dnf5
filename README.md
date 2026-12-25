<!-- SPDX-License-Identifier: GPL-2.0-or-later -->
# snapper-plugin-dnf5

Automatic Snapper pre/post snapshots for DNF5 transactions using the libdnf5 actions plugin.

## Requirements

- Fedora 44 or newer with `dnf5` 5.4+
- `snapper` with an existing configuration (default: `root`)
- `libdnf5-plugin-actions`
- `bash`, `python3`, `procps-ng`

## How it works

The package installs:

- `/usr/libexec/snapper-plugin-dnf5/snapper-collector`
- `/usr/libexec/snapper-plugin-dnf5/snapper-hook`
- `/usr/share/dnf5/libdnf.plugins.conf.d/actions.d/snapper.actions`
- `/etc/snapper-plugin-dnf5.conf`

DNF5 runs the hooks around each transaction:

- `pre_transaction` runs the JSON collector once to query `trans_packages` and write the transaction package lists
- `pre_transaction` builds the description and `important` flag from those lists and creates the pre snapshot
- `post_transaction` checkpoints the RPM SQLite WAL, creates the linked post snapshot and cleans up state

Hooks use `enabled=host-only` so `--installroot` transactions are ignored, and `raise_error=0` so snapshot failures are logged without aborting DNF5. Messages use the DNF5 logger through `log.WARNING` and `log.CRITICAL`.

CLI descriptions are summarized to keep snapshot lists readable. For example, 16 installed packages starting with `rsms-inter-fonts` produce `dnf install 16 packages (rsms-inter-fonts +15)`. Single-package transactions keep the package name, such as `dnf install htop`. GUI transactions use the same summary format with a `GUI` prefix: `GUI update 12 packages (first-package +11)`, `GUI install htop` or `GUI remove 2 packages (tree +1)`. Transactions run with `dnf5 offline _execute` add `offline` to the CLI prefix, for example `dnf offline install htop`.

The config file is authoritative. If it is missing, unreadable or invalid, the plugin logs a critical message and skips the action. If Snapper has no active configuration, the plugin logs a warning with the available config names and skips without aborting DNF5. If `/usr/lib/sysimage/libdnf5` is missing, the pre action stops with a critical message and does not create snapshots.

## Install

```bash
make check
sudo make install
```

For DNF5 releases without `/usr/share/dnf5/libdnf.plugins.conf.d/actions.d`, install the actions file under `/etc`:

```bash
sudo make install ACTIONS_DIR=/etc/dnf/libdnf5-plugins/actions.d
```

If you previously installed a manual actions plugin, remove its files before installing this package so only one hook set runs.

## Configuration

Edit `/etc/snapper-plugin-dnf5.conf`:

```ini
[main]
enabled = true
snapper_config = root
cleanup_algorithm = number
wal_checkpoint = true
state_dir = /run/snapper-plugin-dnf5

[filters]
important_packages = [
    kernel*,
    kernel-core*,
    dracut*,
    systemd*,
]
```

- `snapper_config` must match a file under `/etc/snapper/configs/`. Check names and subvolumes with `snapper list-configs`.
- `cleanup_algorithm` accepts `number`, `timeline`, `empty-pre-post` or empty.
- `important_packages` accepts a multi-line array or an inline comma-separated list. Empty means no package is marked important.
- `wal_checkpoint = false` skips the RPM SQLite checkpoint on `/usr/lib/sysimage/rpm/rpmdb.sqlite`.
- `state_dir` replaces the runtime state directory.

The config file path can be overridden with `SNAPPER_PLUGIN_CONFIG_FILE` (default `/etc/snapper-plugin-dnf5.conf`).

## Verify

```bash
snapper list-configs
sudo dnf install htop
sudo snapper -c root list --columns number,description,userdata
```

Check that a pre/post pair exists with the expected description and that `important=no` appears in the snapshot userdata.

## License

GPL-2.0-or-later. See `LICENSE`.
