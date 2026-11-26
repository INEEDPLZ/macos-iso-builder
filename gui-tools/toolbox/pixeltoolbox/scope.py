"""Engagement scope: the list of systems a project is allowed to touch.

Every Toolbox project has a scope (IPs, CIDR ranges, domains). Tools that
take a network target refuse to run against anything outside it. This keeps
beginners from scanning the wrong address by accident (a typo in an IP can
mean scanning someone else's network), and mirrors the "rules of engagement"
of a real, authorised test.
"""
from __future__ import annotations

import ipaddress
from dataclasses import dataclass, field
from typing import List, Optional, Union
from urllib.parse import urlparse

from .validators import is_hostname

Network = Union[ipaddress.IPv4Network, ipaddress.IPv6Network]


@dataclass
class Scope:
    networks: List[Network] = field(default_factory=list)
    domains: List[str] = field(default_factory=list)   # "example.com" also covers *.example.com

    @classmethod
    def parse(cls, text: str) -> "Scope":
        scope = cls()
        for raw in text.splitlines():
            entry = raw.split("#", 1)[0].strip()
            if not entry:
                continue
            try:
                scope.networks.append(ipaddress.ip_network(entry, strict=False))
                continue
            except ValueError:
                pass
            dom = entry.lower().lstrip("*.").rstrip(".")
            if is_hostname(dom):
                scope.domains.append(dom)
            else:
                raise ValueError(f"not an IP, range or domain: {entry!r}")
        return scope

    @property
    def empty(self) -> bool:
        return not self.networks and not self.domains

    def _host_in_scope(self, host: str) -> bool:
        host = host.lower().rstrip(".")
        try:
            addr = ipaddress.ip_address(host)
            return any(addr in net for net in self.networks)
        except ValueError:
            pass
        return any(host == d or host.endswith("." + d) for d in self.domains)

    def contains(self, target: str) -> bool:
        """Is a target (host, IP, CIDR or URL) entirely inside the scope?"""
        target = target.strip()
        if "://" in target:
            host = urlparse(target).hostname
            return bool(host) and self._host_in_scope(host)
        try:
            net = ipaddress.ip_network(target, strict=False)
            return any(net.version == s.version and net.subnet_of(s) for s in self.networks)
        except ValueError:
            return self._host_in_scope(target)

    def explain(self, target: str) -> Optional[str]:
        if self.empty:
            return ("This project has no scope yet. Add the IPs/domains you are "
                    "allowed to test under Project > Edit scope.")
        if not self.contains(target):
            return (f"'{target}' is outside this project's scope. Only test systems "
                    "you own or have written permission to test.")
        return None
