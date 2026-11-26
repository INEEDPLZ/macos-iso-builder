"""Input validation for Toolbox form fields.

Every value typed into a form goes through here before it can reach a
command line. Commands are always run as an argv list (never through a
shell), and values may not start with '-' unless a field explicitly allows
it, so a form value can never be smuggled in as an extra option.
"""
from __future__ import annotations

import ipaddress
import os
import re
from typing import Optional
from urllib.parse import urlparse

_HOST_LABEL = re.compile(r"^(?!-)[A-Za-z0-9-]{1,63}(?<!-)$")


class ValidationError(ValueError):
    pass


def _basic(value: str, allow_dash: bool = False) -> str:
    value = value.strip()
    if any(c in value for c in "\x00\r\n"):
        raise ValidationError("must be a single line")
    if value.startswith("-") and not allow_dash:
        raise ValidationError("may not start with '-'")
    return value


def is_hostname(value: str) -> bool:
    if len(value) > 253 or not value:
        return False
    value = value.rstrip(".")
    labels = value.split(".")
    return all(_HOST_LABEL.match(lbl) for lbl in labels)


def validate_target(value: str) -> str:
    """Hostname, IPv4/IPv6 address or CIDR network."""
    value = _basic(value)
    if not value:
        raise ValidationError("a target is required")
    try:
        ipaddress.ip_network(value, strict=False)
        return value
    except ValueError:
        pass
    if is_hostname(value):
        return value
    raise ValidationError("enter a hostname, IP address or CIDR range (e.g. 10.0.0.0/24)")


def validate_url(value: str) -> str:
    value = _basic(value)
    parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValidationError("enter a full URL starting with http:// or https://")
    return value


def validate_ports(value: str) -> str:
    value = _basic(value).replace(" ", "")
    if not re.fullmatch(r"\d+(-\d+)?(,\d+(-\d+)?)*", value):
        raise ValidationError("ports look like 22,80,443 or 1-1024")
    for part in value.split(","):
        nums = [int(n) for n in part.split("-")]
        if any(n < 1 or n > 65535 for n in nums) or (len(nums) == 2 and nums[0] > nums[1]):
            raise ValidationError(f"invalid port range {part!r}")
    return value


def validate_int(value: str, minimum: Optional[int] = None, maximum: Optional[int] = None) -> str:
    value = _basic(value)
    if not re.fullmatch(r"\d+", value):
        raise ValidationError("must be a whole number")
    n = int(value)
    if minimum is not None and n < minimum:
        raise ValidationError(f"must be at least {minimum}")
    if maximum is not None and n > maximum:
        raise ValidationError(f"must be at most {maximum}")
    return value


def validate_file(value: str, must_exist: bool = True) -> str:
    value = _basic(value, allow_dash=False)
    value = os.path.expanduser(value)
    if must_exist and not os.path.isfile(value):
        raise ValidationError("file not found")
    return value


def validate_dir(value: str, must_exist: bool = True) -> str:
    value = os.path.expanduser(_basic(value))
    if must_exist and not os.path.isdir(value):
        raise ValidationError("folder not found")
    return value


def validate_iface(value: str) -> str:
    value = _basic(value)
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,15}", value):
        raise ValidationError("not a valid interface name")
    return value


def validate_string(value: str, pattern: Optional[str] = None, allow_dash: bool = False) -> str:
    value = _basic(value, allow_dash=allow_dash)
    if pattern and not re.fullmatch(pattern, value):
        raise ValidationError("value has an unexpected format")
    return value
