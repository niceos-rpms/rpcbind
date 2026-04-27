Name:           rpcbind
Version:        1.2.7
Release:        1%{?dist}

Summary:        rpcbind - server for converting RPC program numbers into universal addresses
Summary(ru):    rpcbind — сервер для преобразования числовых RPC-программ в универсальные адреса

License:        BSD
URL:            http://nfsv4.bullopensource.org
Source0:        http://downloads.sourceforge.net/rpcbind/%{name}-%{version}.tar.bz2
Source1:        %{name}.service
Source2:        %{name}.socket
Source3:        %{name}.sysconfig
Source4:        rpcbind.sysusers.conf
Patch0:         https://www.linuxfromscratch.org/patches/blfs/12.2/rpcbind-1.2.7-vulnerability_fixes-1.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  libtirpc-devel
BuildRequires:  systemd-devel

Requires:       libtirpc
Requires:       systemd
Requires(pre):  /usr/sbin/groupadd
Requires(pre):  /usr/sbin/useradd
Requires(pre):  systemd-rpm-macros
Requires(post): /usr/bin/chown

Provides:       portmap = %{version}-%{release}

%description
rpcbind is a server that maps RPC program numbers to universal addresses.
It is required for Remote Procedure Call (RPC) services that use various
transport protocols. This package provides the rpcbind daemon and related
utilities.

%description -l ru
rpcbind — сервер, сопоставляющий числовые идентификаторы программ RPC с
универсальными адресами. Он необходим для работы сервисов удалённого вызова
процедур (RPC), использующих различные транспортные протоколы. Пакет включает
демон rpcbind и связанные утилиты.

%prep
%autosetup -p1

%build
sed -i "/servname/s:%{name}:sunrpc:" src/%{name}.c
%configure \
    --enable-warmstarts \
    --disable-debug \
    --with-statedir=%{_sharedstatedir}/%{name} \
    --with-rpcuser=rpc
%make_build

%install
%make_install %{?_smp_mflags}

mkdir -p \
    %{buildroot}%{_sharedstatedir}/%{name} \
    %{buildroot}%{_unitdir} \
    %{buildroot}%{_sysconfdir}/sysconfig

install -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/
install -m 0644 %{SOURCE2} %{buildroot}%{_unitdir}/
install -m 0644 %{SOURCE3} %{buildroot}%{_sysconfdir}/sysconfig/%{name}

install -vdm 755 %{buildroot}%{_presetdir}
cat > %{buildroot}%{_presetdir}/50-%{name}.preset << EOF
disable %{name}.socket
disable %{name}.service
EOF

install -p -D -m 0644 %{SOURCE4} %{buildroot}%{_sysusersdir}/%{name}.sysusers.conf

%if 0%{?with_check}
%check
make %{?_smp_mflags} check
%endif

# RU: Секция %clean устарела, но сохранена без изменений семантики исходного spec.
# EN: The %clean section is obsolete, but kept to preserve the original spec semantics.
%clean
rm -rf %{buildroot}/*

%preun
%systemd_preun %{name}.service %{name}.socket

%post
/sbin/ldconfig
if [ $1 -eq 1 ]; then
  chown -v root:sys %{_sharedstatedir}/%{name}
fi
%systemd_post %{name}.socket %{name}.service

%postun
/sbin/ldconfig
%systemd_postun_with_restart %{name}.service %{name}.socket

%files
%config(noreplace) %{_sysconfdir}/sysconfig/%{name}
%{_sbindir}/*
%{_bindir}/*
%{_mandir}/man8/*
%dir %{_localstatedir}/lib/%{name}
%{_unitdir}/*
%{_presetdir}/50-%{name}.preset
%{_sysusersdir}/%{name}.sysusers.conf

%changelog
* Sat Jan 10 2026 NiceOS Team <niceos@ncsgp.ru> - 1.2.7-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
