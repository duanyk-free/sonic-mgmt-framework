#!/usr/bin/python
###########################################################################
#
# Copyright 2024 Broadcom.  The term "Broadcom" refers to Broadcom Inc. and/or
# its subsidiaries.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
###########################################################################

"""
Shared library for 'show running-config' support.

This module contains:
- Per-feature data-fetching functions (get_*_running_config_lines)
- Aggregate handler (show_running_config_all)
- Feature registry for display ordering

Each feature's data-fetching function queries the REST API and returns
a list of CLI command strings that can be replayed to recreate the config.
"""

import sys
import cli_client as cc
from rpipe_utils import pipestr
from scripts.render_cli import show_cli_output


# ============================================================================
# VXLAN Running Config
# ============================================================================

def get_vxlan_running_config_lines():
    """Return VXLAN config as CLI command strings, or empty list."""
    lines = []
    aa = cc.ApiClient()

    # VXLAN tunnels
    resp = aa.get(cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL'))
    if resp.ok() and resp.content:
        tunnels = resp.content.get(
            'sonic-vxlan:VXLAN_TUNNEL', {}).get('VXLAN_TUNNEL_LIST', [])
        for t in tunnels:
            lines.append("vxlan tunnel {} {}".format(
                t.get('tunnel_name', ''), t.get('src_ip', '')))

    # VXLAN VLAN-VNI maps
    resp = aa.get(cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL_MAP'))
    if resp.ok() and resp.content:
        maps = resp.content.get(
            'sonic-vxlan:VXLAN_TUNNEL_MAP', {}).get('VXLAN_TUNNEL_MAP_LIST', [])
        for m in maps:
            lines.append("vxlan map {} {} {}".format(
                m.get('tunnel_name', ''), m.get('vlan', ''), m.get('vni', '')))

    # VXLAN EVPN NVOs
    resp = aa.get(cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_EVPN_NVO'))
    if resp.ok() and resp.content:
        nvos = resp.content.get(
            'sonic-vxlan:VXLAN_EVPN_NVO', {}).get('VXLAN_EVPN_NVO_LIST', [])
        for n in nvos:
            lines.append("vxlan evpn_nvo {} {}".format(
                n.get('nvo_name', ''), n.get('source_vtep', '')))

    return lines


# ============================================================================
# MCLAG Running Config
# ============================================================================

def get_mclag_running_config_lines():
    """Return MCLAG config as CLI command strings, or empty list."""
    lines = []
    aa = cc.ApiClient()

    # MCLAG domains
    resp = aa.get(cc.Path('/restconf/data/sonic-mclag:sonic-mclag/MCLAG_DOMAIN'))
    if resp.ok() and resp.content:
        domains = resp.content.get(
            'sonic-mclag:MCLAG_DOMAIN', {}).get('MCLAG_DOMAIN_LIST', [])
        for d in domains:
            domain_id = d.get('domain_id', '')
            lines.append("mclag domain {}".format(domain_id))
            if d.get('source_ip'):
                lines.append(" source-ip {}".format(d['source_ip']))
            if d.get('peer_ip'):
                lines.append(" peer-ip {}".format(d['peer_ip']))
            if d.get('peer_link'):
                lines.append(" peer-link {}".format(d['peer_link']))
            if d.get('keepalive_interval'):
                lines.append(" keepalive-interval {}".format(d['keepalive_interval']))
            if d.get('session_timeout'):
                lines.append(" session-timeout {}".format(d['session_timeout']))
            lines.append(" exit")

    # MCLAG interfaces
    resp = aa.get(cc.Path('/restconf/data/sonic-mclag:sonic-mclag/MCLAG_INTERFACE'))
    if resp.ok() and resp.content:
        intfs = resp.content.get(
            'sonic-mclag:MCLAG_INTERFACE', {}).get('MCLAG_INTERFACE_LIST', [])
        for i in intfs:
            lines.append("mclag interface {} {}".format(
                i.get('domain_id', ''), i.get('if_name', '')))

    return lines


# ============================================================================
# Interface Running Config (OpenConfig path)
# ============================================================================

def _get_interface_running_config_lines():
    """Return interface config as CLI command strings, or empty list."""
    lines = []
    aa = cc.ApiClient()

    resp = aa.get(cc.Path('/restconf/data/openconfig-interfaces:interfaces'))
    if not resp.ok() or not resp.content:
        return lines

    interfaces = resp.content.get(
        'openconfig-interfaces:interfaces', {}).get('interface', [])
    for intf in interfaces:
        name = intf.get('name', '')
        config = intf.get('config', {})
        if not config:
            continue

        lines.append("interface Ethernet {}".format(name))

        # Admin state
        enabled = config.get('enabled')
        if enabled is False:
            lines.append(" shutdown")

        # MTU
        mtu = config.get('mtu')
        if mtu is not None:
            lines.append(" mtu {}".format(mtu))

        # Description
        desc = config.get('description')
        if desc:
            lines.append(" description {}".format(desc))

        # IP addresses (from subinterfaces)
        for subif in intf.get('subinterfaces', {}).get('subinterface', []):
            ipv4 = subif.get('openconfig-if-ip:ipv4', {})
            for addr in ipv4.get('addresses', {}).get('address', []):
                ip = addr.get('ip', '')
                prefix = addr.get('config', {}).get('prefix-length', '')
                if ip and prefix:
                    lines.append(" ip address {}/{}".format(ip, prefix))
            ipv6 = subif.get('openconfig-if-ip:ipv6', {})
            for addr in ipv6.get('addresses', {}).get('address', []):
                ip = addr.get('ip', '')
                prefix = addr.get('config', {}).get('prefix-length', '')
                if ip and prefix:
                    lines.append(" ipv6 address {}/{}".format(ip, prefix))

        lines.append(" exit")
        lines.append("")

    return lines


# ============================================================================
# LLDP Running Config (OpenConfig path)
# ============================================================================

def _get_lldp_running_config_lines():
    """Return LLDP config as CLI command strings, or empty list."""
    lines = []
    aa = cc.ApiClient()

    resp = aa.get(cc.Path('/restconf/data/openconfig-lldp:lldp'))
    if not resp.ok() or not resp.content:
        return lines

    lldp = resp.content.get('openconfig-lldp:lldp', {})
    config = lldp.get('config', {})
    if not config:
        return lines

    enabled = config.get('enabled')
    if enabled is True:
        lines.append("lldp enable")
    elif enabled is False:
        lines.append("no lldp enable")

    return lines


# ============================================================================
# Feature Registry
# ============================================================================

FEATURES = [
    # (display_name, handler_function)
    ("Interface", _get_interface_running_config_lines),
    ("VXLAN",     get_vxlan_running_config_lines),
    ("MCLAG",     get_mclag_running_config_lines),
    ("LLDP",      _get_lldp_running_config_lines),
]

# Map CLI feature names → (display_name, handler)
FEATURE_MAP = {
    "interface": ("Interface", _get_interface_running_config_lines),
    "vxlan":     ("VXLAN",     get_vxlan_running_config_lines),
    "mclag":     ("MCLAG",     get_mclag_running_config_lines),
    "lldp":      ("LLDP",      _get_lldp_running_config_lines),
}


# ============================================================================
# Running-Configuration Handler
# ============================================================================

def show_running_configuration(args):
    """
    Handler for 'show running-configuration'.

    With no feature argument: aggregates all registered features.
    With a feature argument (e.g. 'vxlan'): shows only that feature.
    """
    template = args[0]
    feature_name = args[1] if len(args) > 1 else ""

    if feature_name:
        # Show single feature
        if feature_name not in FEATURE_MAP:
            print("%Error: unknown feature '{}'".format(feature_name))
            return
        display_name, handler = FEATURE_MAP[feature_name]
        try:
            lines = handler()
        except Exception:
            lines = []
        if lines:
            show_cli_output(template,
                            {"sections": [{"name": display_name, "lines": lines}]})
        else:
            print("No {} configuration found".format(display_name))
    else:
        # Aggregate all features
        sections = []
        for name, handler in FEATURES:
            try:
                lines = handler()
                if lines:
                    sections.append({"name": name, "lines": lines})
            except Exception:
                pass
        if sections:
            show_cli_output(template, {"sections": sections})
        else:
            print("No running configuration exists")


def run(func, args):
    if func == 'show_running_configuration':
        show_running_configuration(args)
        return
    else:
        print("%Error: not implemented")
        exit(1)


if __name__ == '__main__':
    pipestr().write(sys.argv)
    run(sys.argv[1], sys.argv[2:])
