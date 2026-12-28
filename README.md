<!-- SPDX-License-Identifier: GPL-2.0-or-later -->
# snapper-plugin-dnf5

Automatic Snapper pre/post snapshots for DNF5 transactions using the libdnf5 actions plugin.

## Requirements

- Fedora 44 or newer with `dnf5` 5.4+
- `snapper` with an existing configuration (default: `root`)
- `libdnf5-plugin-actions`
- `python3`

## How it works

The package installs:

- `/usr/libexec/snapper-plugin-dnf5/snapper-dnf5-action`
- `/usr/share/snapper-plugin-dnf5/dnf5-action.conf`
- `/usr/share/dnf5/libdnf.plugins.conf.d/actions.d/snapper.actions`
- `/etc/snapper-plugin-dnf5.conf` (local override, empty by default)

DNF5 runs the same Python action in JSON mode around each transaction:

- `pre` queries `trans_packages`, creates the pre snapshot with `snapper` and stores the state in libdnf5 `actions_vars` under namespaced `snapper_dnf5_*` keys. `pre_number` is written last as the commit marker.
- `post` validates the stored values, creates the linked post snapshot and clears its variables.

There is no Bash hook, collector process, runtime state directory or WAL checkpoint. If the process dies between `pre` and `post`, or `post` fails, the unpaired pre snapshot is left untouched for Snapper cleanup limits.

Both hooks use `enabled=host-only` so `--installroot` transactions are ignored, and `raise_error=0` so action errors are logged without aborting DNF5. Empty transactions and reason-change-only transactions are skipped, as is the transaction removing this package. Package name matching uses both incoming and outgoing packages.

CLI descriptions are summarized to keep snapshot lists readable. For example, installing two packages starting with `cowsay` produces `dnf install 2 packages (cowsay +1)`. Single-package transactions keep the package name, such as `dnf install htop`. GUI transactions use the same summary format with a `GUI` prefix: `GUI update 12 packages (first-package +11)`, `GUI install htop` or `GUI remove 2 packages (tree +1)`. Transactions run with `dnf5 offline _execute` add `offline` to the CLI prefix, for example `dnf offline install htop`.

## Failure handling

- Invalid or unreadable configuration logs a warning and skips the snapshot without stopping DNF5. Unknown keys and sections are warned about and ignored.
- If `trans_packages` cannot be read, the snapshot degrades to the generic `dnf5 transaction` description with `important=no` and a warning.
- `fail_on_error=false` is the default: pre snapshot failures are logged and DNF5 continues. With `fail_on_error=true`, only a controlled failure to create the pre snapshot requests a transaction stop via the actions `stop` operation. Configuration errors, channel errors and post snapshot failures never stop the transaction.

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

The factory configuration is `/usr/share/snapper-plugin-dnf5/dnf5-action.conf`. Create or edit `/etc/snapper-plugin-dnf5.conf` with only the keys to override; unset keys keep their factory values:

```ini
[main]
enabled = true
snapper_config = root
cleanup_algorithm = number
fail_on_error = false
important_packages = [
    kernel*,
    dracut*,
    systemd*,
]
```

- `snapper_config` must match a file under `/etc/snapper/configs/`. Check names and subvolumes with `snapper list-configs`.
- `cleanup_algorithm` accepts `number`, `timeline`, `empty-pre-post` or empty.
- `important_packages` accepts a multi-line bracketed list or a whitespace/comma-separated list. Empty means no package is marked important.
- Inline comments with `#` or `;` are supported.

The config path can be overridden with `SNAPPER_PLUGIN_CONFIG_FILE` (default `/etc/snapper-plugin-dnf5.conf`); that file is still merged per key with the factory config.

### Migrating from 0.1.x

- `wal_checkpoint` and `state_dir` were removed and are ignored with a warning.
- `[filters] important_packages` is still read as a deprecated fallback with a warning; move it to `[main] important_packages`.

## Verify

```bash
snapper list-configs
sudo dnf install htop
sudo snapper -c root list --columns number,description,userdata
```

Check that a pre/post pair exists with the expected description and that `important=no` or `important=yes` appears in the snapshot userdata.

## License

GPL-2.0-or-later. See `LICENSE`.
