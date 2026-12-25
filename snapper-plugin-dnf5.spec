Name:           snapper-plugin-dnf5
Version:        0.1.4
Release:        1%{?dist}
Summary:        Snapper snapshots for DNF5 transactions

License:        GPL-2.0-or-later
URL:            https://github.com/JMarcosHP/snapper-plugin-dnf5
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  make
BuildRequires:  bash
BuildRequires:  python3
BuildRequires:  sed

Requires:       bash
Requires:       coreutils
Requires:       gawk
Requires:       grep
# 5.4 adds the /usr/share plugin directory and actions JSON/log support.
Requires:       libdnf5-plugin-actions >= 5.4.0
Requires:       procps-ng
Requires:       python3
Requires:       sed
Requires:       snapper

%description
Automatic Snapper snapshots before and after DNF5 transactions using the
libdnf5 actions plugin. It summarizes transaction descriptions, marks
critical package changes with important=yes, and checkpoints the RPM
SQLite WAL before the after snapshot.

%prep
%autosetup

%build
%make_build

%check
%make_build check

%install
%make_install LIBEXECDIR=%{_libexecdir} DATADIR=%{_datadir} SYSCONFDIR=%{_sysconfdir}

%files
%license LICENSE
%doc README.md
%config(noreplace) %{_sysconfdir}/snapper-plugin-dnf5.conf
%dir %{_libexecdir}/snapper-plugin-dnf5
%{_libexecdir}/snapper-plugin-dnf5/snapper-collector
%{_libexecdir}/snapper-plugin-dnf5/snapper-hook
%dir %{_datadir}/dnf5/libdnf.plugins.conf.d/actions.d
%{_datadir}/dnf5/libdnf.plugins.conf.d/actions.d/snapper.actions

%changelog
* Fri Dec 25 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.1.4-1
- Update GPLv2 license text to the current official wording

* Fri Dec 25 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.1.3-1
- Relicense to GPL-2.0-or-later

* Wed Dec 23 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.1.2-1
- Summarize GUI transaction descriptions with package counts
- Mark offline transactions in snapshot descriptions

* Wed Dec 23 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.1.1-1
- Skip snapshots when the package itself is being removed
- Guard the post hook when the helper is no longer present

* Wed Dec 23 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.1.0-1
- Initial release
