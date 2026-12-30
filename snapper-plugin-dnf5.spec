Name:           snapper-plugin-dnf5
Version:        0.2.2
Release:        1%{?dist}
Summary:        Snapper snapshots for DNF5 transactions

License:        GPL-2.0-or-later
URL:            https://github.com/JMarcosHP/snapper-plugin-dnf5
Source0:        %{url}/archive/v%{version}/%{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  make
BuildRequires:  python3
BuildRequires:  sed

# 5.4 adds the /usr/share plugin directory and actions JSON/log support.
Requires:       libdnf5-plugin-actions >= 5.4.0
Requires:       python3
Requires:       snapper

%description
Automatic Snapper snapshots before and after DNF5 transactions using the
libdnf5 actions plugin. A single Python action queries transaction packages,
summarizes descriptions, marks critical package changes with important=yes,
and stores the pre/post state in libdnf5 actions_vars.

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
%{_libexecdir}/snapper-plugin-dnf5/snapper-dnf5-action
%dir %{_datadir}/snapper-plugin-dnf5
%{_datadir}/snapper-plugin-dnf5/dnf5-action.conf
%dir %{_datadir}/dnf5/libdnf.plugins.conf.d/actions.d
%{_datadir}/dnf5/libdnf.plugins.conf.d/actions.d/snapper.actions

%changelog
* Wed Dec 30 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.2.2-1
- Backport born-unconfirmed marking, 150s snapper timeout and the
  restricted boot/firmware important_packages list from upstream

* Mon Dec 28 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.2.1-1
- Expand default important_packages with Fedora/RPM Fusion and openSUSE
  patterns for kernel, firmware, NVIDIA, AMD, Mesa/Vulkan and ROCm

* Mon Dec 28 2026 JMarcosHP <jehuherrerap@hotmail.com> - 0.2.0-1
- Backport the single Python DNF5 action with actions_vars state,
  per-key config merge, fail_on_error and empty/reason-only skips
- Drop the Bash hook, collector, state_dir and RPM WAL checkpoint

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
