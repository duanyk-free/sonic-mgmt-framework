#!/usr/bin/python3
###########################################################################
#
# Copyright 2019 Dell, Inc.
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

import sys
from cli_client import ApiClient, Path
from rpipe_utils import pipestr
from scripts.render_cli import show_cli_output


def vxlan_root_path():
    """Build REST path for the whole sonic-vxlan container (used by show running)."""
    return Path("/restconf/data/sonic-vxlan:sonic-vxlan")


def vxlan_tunnel_path(name=None):
    """Build REST path for VXLAN_TUNNEL container."""
    p = Path("/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL")
    if name is None:
        return p.join("VXLAN_TUNNEL_LIST")
    return p.join("VXLAN_TUNNEL_LIST={name}", name=name)


def vxlan_tunnel_map_path(name=None, mapname=None):
    """Build REST path for VXLAN_TUNNEL_MAP container."""
    p = Path("/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL_MAP")
    if name is None or mapname is None:
        return p.join("VXLAN_TUNNEL_MAP_LIST")
    return p.join("VXLAN_TUNNEL_MAP_LIST={name},{mapname}", name=name, mapname=mapname)


def vxlan_evpn_nvo_path(name=None):
    """Build REST path for VXLAN_EVPN_NVO container."""
    p = Path("/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_EVPN_NVO")
    if name is None:
        return p.join("VXLAN_EVPN_NVO_LIST")
    return p.join("VXLAN_EVPN_NVO_LIST={name}", name=name)


def check_ok(resp):
    if not resp.ok():
        print(resp.error_message())
        return 1
    return 0


def render(path, template):
    resp = ApiClient().get(path, ignore404=True)
    if not resp.ok():
        print(resp.error_message())
        return 1
    if resp.content:
        show_cli_output(template, resp.content)
    return 0


class Handlers:
    # ================================================================
    # VXLAN_TUNNEL - Create / Delete tunnel entry
    # ================================================================
    @staticmethod
    def patch_list_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list(name):
        body = {"sonic-vxlan:VXLAN_TUNNEL_LIST": [{"name": name}]}
        resp = ApiClient().patch(vxlan_tunnel_path(), body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list(name):
        resp = ApiClient().delete(vxlan_tunnel_path(name))
        return check_ok(resp)

    # ================================================================
    # VXLAN_TUNNEL - src_ip attribute
    # ================================================================
    @staticmethod
    def patch_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list_src_ip(name, ip):
        path = vxlan_tunnel_path(name).join("src_ip")
        body = {"sonic-vxlan:src_ip": ip}
        resp = ApiClient().patch(path, body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list_src_ip(name):
        path = vxlan_tunnel_path(name).join("src_ip")
        resp = ApiClient().delete(path)
        return check_ok(resp)

    # ================================================================
    # VXLAN_TUNNEL - dst_ip attribute
    # ================================================================
    @staticmethod
    def patch_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list_dst_ip(name, ip):
        path = vxlan_tunnel_path(name).join("dst_ip")
        body = {"sonic-vxlan:dst_ip": ip}
        resp = ApiClient().patch(path, body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list_dst_ip(name):
        path = vxlan_tunnel_path(name).join("dst_ip")
        resp = ApiClient().delete(path)
        return check_ok(resp)

    # ================================================================
    # VXLAN_TUNNEL - ttl_mode attribute
    # ================================================================
    @staticmethod
    def patch_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list_ttl_mode(name, mode):
        path = vxlan_tunnel_path(name).join("ttl_mode")
        body = {"sonic-vxlan:ttl_mode": mode}
        resp = ApiClient().patch(path, body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_tunnel_vxlan_tunnel_list_ttl_mode(name):
        path = vxlan_tunnel_path(name).join("ttl_mode")
        resp = ApiClient().delete(path)
        return check_ok(resp)

    # ================================================================
    # VXLAN_TUNNEL_MAP - Create / Delete mapping entry
    # ================================================================
    @staticmethod
    def patch_list_sonic_vxlan_sonic_vxlan_vxlan_tunnel_map_vxlan_tunnel_map_list(name, mapname, vlan, vni):
        body = {"sonic-vxlan:VXLAN_TUNNEL_MAP_LIST": [{
            "name": name,
            "mapname": mapname,
            "vlan": vlan,
            "vni": int(vni),
        }]}
        resp = ApiClient().patch(vxlan_tunnel_map_path(), body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_tunnel_map_vxlan_tunnel_map_list(name, mapname):
        resp = ApiClient().delete(vxlan_tunnel_map_path(name, mapname))
        return check_ok(resp)

    # ================================================================
    # VXLAN_EVPN_NVO - Create / Delete NVO entry
    # ================================================================
    @staticmethod
    def patch_list_sonic_vxlan_sonic_vxlan_vxlan_evpn_nvo_vxlan_evpn_nvo_list(name, source_vtep):
        body = {"sonic-vxlan:VXLAN_EVPN_NVO_LIST": [{
            "name": name,
            "source_vtep": source_vtep,
        }]}
        resp = ApiClient().patch(vxlan_evpn_nvo_path(), body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_evpn_nvo_vxlan_evpn_nvo_list(name):
        resp = ApiClient().delete(vxlan_evpn_nvo_path(name))
        return check_ok(resp)

    # ================================================================
    # VXLAN_EVPN_NVO - source_vtep attribute
    # ================================================================
    @staticmethod
    def patch_sonic_vxlan_sonic_vxlan_vxlan_evpn_nvo_vxlan_evpn_nvo_list_source_vtep(name, vtep):
        path = vxlan_evpn_nvo_path(name).join("source_vtep")
        body = {"sonic-vxlan:source_vtep": vtep}
        resp = ApiClient().patch(path, body)
        return check_ok(resp)

    @staticmethod
    def delete_sonic_vxlan_sonic_vxlan_vxlan_evpn_nvo_vxlan_evpn_nvo_list_source_vtep(name):
        path = vxlan_evpn_nvo_path(name).join("source_vtep")
        resp = ApiClient().delete(path)
        return check_ok(resp)

    # ================================================================
    # SHOW commands
    # ================================================================
    @staticmethod
    def get_sonic_vxlan_sonic_vxlan_vxlan_tunnel(template):
        return render(vxlan_tunnel_path(), template)

    @staticmethod
    def get_sonic_vxlan_sonic_vxlan_vxlan_tunnel_map(template):
        return render(vxlan_tunnel_map_path(), template)

    @staticmethod
    def get_sonic_vxlan_sonic_vxlan_vxlan_evpn_nvo(template):
        return render(vxlan_evpn_nvo_path(), template)

    # ================================================================
    # SHOW running-config vxlan
    #
    # Fetches the whole sonic-vxlan container in one GET so the
    # running-config template can emit all three sub-containers
    # (VXLAN_TUNNEL / VXLAN_TUNNEL_MAP / VXLAN_EVPN_NVO) as a flat
    # list of CLI configuration commands.
    # ================================================================
    @staticmethod
    def show_running_vxlan(template):
        return render(vxlan_root_path(), template)


def run(func, args):
    return getattr(Handlers, func)(*args)


if __name__ == '__main__':
    pipestr().write(sys.argv)
    func = sys.argv[1]
    run(func, sys.argv[2:])
