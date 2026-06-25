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

import sys
import json
import collections
import cli_client as cc
from rpipe_utils import pipestr
from scripts.render_cli import show_cli_output


def invoke(func, args):
    body = None
    aa = cc.ApiClient()

    #######################################
    # VXLAN_TUNNEL Table - START
    #######################################

    # Create/Update VXLAN tunnel
    if func == 'patch_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_VXLAN_TUNNEL_LIST':
        keypath = cc.Path(
            '/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL/VXLAN_TUNNEL_LIST={tunnel_name}',
            tunnel_name=args[0])
        body = {
            "sonic-vxlan:VXLAN_TUNNEL_LIST": [
                {
                    "tunnel_name": args[0],
                    "src_ip": args[1]
                }
            ]
        }
        return aa.patch(keypath, body)

    # Delete VXLAN tunnel
    if func == 'delete_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_VXLAN_TUNNEL_LIST':
        keypath = cc.Path(
            '/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL/VXLAN_TUNNEL_LIST={tunnel_name}',
            tunnel_name=args[0])
        return aa.delete(keypath)

    #######################################
    # VXLAN_TUNNEL Table - END
    #######################################

    #######################################
    # VXLAN_TUNNEL_MAP Table - START
    #######################################

    # Create/Update VXLAN tunnel map (VLAN-VNI mapping)
    if func == 'patch_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_MAP_VXLAN_TUNNEL_MAP_LIST':
        keypath = cc.Path(
            '/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL_MAP/VXLAN_TUNNEL_MAP_LIST={tunnel_name},{vlan}',
            tunnel_name=args[0], vlan=args[1])
        body = {
            "sonic-vxlan:VXLAN_TUNNEL_MAP_LIST": [
                {
                    "tunnel_name": args[0],
                    "vlan": int(args[1]),
                    "vni": int(args[2])
                }
            ]
        }
        return aa.patch(keypath, body)

    # Delete VXLAN tunnel map
    if func == 'delete_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_MAP_VXLAN_TUNNEL_MAP_LIST':
        keypath = cc.Path(
            '/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL_MAP/VXLAN_TUNNEL_MAP_LIST={tunnel_name},{vlan}',
            tunnel_name=args[0], vlan=args[1])
        return aa.delete(keypath)

    #######################################
    # VXLAN_TUNNEL_MAP Table - END
    #######################################

    #######################################
    # VXLAN_EVPN_NVO Table - START
    #######################################

    # Create/Update EVPN NVO
    if func == 'patch_sonic_vxlan_sonic_vxlan_VXLAN_EVPN_NVO_VXLAN_EVPN_NVO_LIST':
        keypath = cc.Path(
            '/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_EVPN_NVO/VXLAN_EVPN_NVO_LIST={nvo_name}',
            nvo_name=args[0])
        body = {
            "sonic-vxlan:VXLAN_EVPN_NVO_LIST": [
                {
                    "nvo_name": args[0],
                    "source_vtep": args[1]
                }
            ]
        }
        return aa.patch(keypath, body)

    # Delete EVPN NVO
    if func == 'delete_sonic_vxlan_sonic_vxlan_VXLAN_EVPN_NVO_VXLAN_EVPN_NVO_LIST':
        keypath = cc.Path(
            '/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_EVPN_NVO/VXLAN_EVPN_NVO_LIST={nvo_name}',
            nvo_name=args[0])
        return aa.delete(keypath)

    #######################################
    # VXLAN_EVPN_NVO Table - END
    #######################################

    #######################################
    # Get APIs - START
    #######################################

    # Get all VXLAN data
    if func == 'get_sonic_vxlan_sonic_vxlan':
        keypath = cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan')
        return aa.get(keypath)

    # Get VXLAN_TUNNEL container
    if func == 'get_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL':
        keypath = cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL')
        return aa.get(keypath)

    # Get VXLAN_TUNNEL_MAP container
    if func == 'get_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_MAP':
        keypath = cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_TUNNEL_MAP')
        return aa.get(keypath)

    # Get VXLAN_EVPN_NVO container
    if func == 'get_sonic_vxlan_sonic_vxlan_VXLAN_EVPN_NVO':
        keypath = cc.Path('/restconf/data/sonic-vxlan:sonic-vxlan/VXLAN_EVPN_NVO')
        return aa.get(keypath)

    #######################################
    # Get APIs - END
    #######################################

    else:
        print("%Error: not implemented")
        exit(1)


def show_vxlan_tunnel(args):
    """Show VXLAN tunnel information"""
    api_response = invoke('get_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL', [])
    if api_response.ok():
        response = api_response.content
        if response is not None and len(response) != 0:
            tunnel_list = response.get('sonic-vxlan:VXLAN_TUNNEL', {}).get('VXLAN_TUNNEL_LIST', [])
            show_cli_output(args[0], {'VXLAN_TUNNEL_LIST': tunnel_list})
        else:
            print("No VXLAN tunnels configured")
    else:
        print(api_response.error_message())
    return


def show_vxlan_vlanvni_map(args):
    """Show VXLAN VLAN-VNI mapping information"""
    api_response = invoke('get_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_MAP', [])
    if api_response.ok():
        response = api_response.content
        if response is not None and len(response) != 0:
            map_list = response.get('sonic-vxlan:VXLAN_TUNNEL_MAP', {}).get('VXLAN_TUNNEL_MAP_LIST', [])
            show_cli_output(args[0], {'VXLAN_TUNNEL_MAP_LIST': map_list})
        else:
            print("No VXLAN VLAN-VNI mappings configured")
    else:
        print(api_response.error_message())
    return


def show_vxlan_evpn_nvo(args):
    """Show VXLAN EVPN NVO information"""
    api_response = invoke('get_sonic_vxlan_sonic_vxlan_VXLAN_EVPN_NVO', [])
    if api_response.ok():
        response = api_response.content
        if response is not None and len(response) != 0:
            nvo_list = response.get('sonic-vxlan:VXLAN_EVPN_NVO', {}).get('VXLAN_EVPN_NVO_LIST', [])
            show_cli_output(args[0], {'VXLAN_EVPN_NVO_LIST': nvo_list})
        else:
            print("No VXLAN EVPN NVOs configured")
    else:
        print(api_response.error_message())
    return


def show_running_config_vxlan(args):
    """Show running configuration for VXLAN"""
    running_config = {'tunnels': [], 'maps': [], 'nvos': []}

    # Get all VXLAN tunnels
    api_response = invoke('get_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL', [])
    if api_response.ok():
        response = api_response.content
        if response is not None and len(response) != 0:
            running_config['tunnels'] = response.get(
                'sonic-vxlan:VXLAN_TUNNEL', {}).get('VXLAN_TUNNEL_LIST', [])

    # Get all VXLAN tunnel maps
    api_response = invoke('get_sonic_vxlan_sonic_vxlan_VXLAN_TUNNEL_MAP', [])
    if api_response.ok():
        response = api_response.content
        if response is not None and len(response) != 0:
            running_config['maps'] = response.get(
                'sonic-vxlan:VXLAN_TUNNEL_MAP', {}).get('VXLAN_TUNNEL_MAP_LIST', [])

    # Get all EVPN NVOs
    api_response = invoke('get_sonic_vxlan_sonic_vxlan_VXLAN_EVPN_NVO', [])
    if api_response.ok():
        response = api_response.content
        if response is not None and len(response) != 0:
            running_config['nvos'] = response.get(
                'sonic-vxlan:VXLAN_EVPN_NVO', {}).get('VXLAN_EVPN_NVO_LIST', [])

    if (running_config['tunnels'] or running_config['maps'] or
            running_config['nvos']):
        show_cli_output(args[0], running_config)
    else:
        print("No VXLAN configuration found")
    return


def run(func, args):

    # show commands
    try:
        if func == 'show_vxlan_tunnel':
            show_vxlan_tunnel(args)
            return
        if func == 'show_vxlan_vlanvni_map':
            show_vxlan_vlanvni_map(args)
            return
        if func == 'show_vxlan_evpn_nvo':
            show_vxlan_evpn_nvo(args)
            return
        if func == 'show_running_config_vxlan':
            show_running_config_vxlan(args)
            return
    except Exception as e:
        print(sys.exc_value)
        return

    # config commands
    try:
        api_response = invoke(func, args)

        if api_response.ok():
            response = api_response.content
            if response is not None:
                print("Error: {}".format(str(response)))
        else:
            try:
                error_data = api_response.content['ietf-restconf:errors']['error'][0]
                if 'error-message' in error_data:
                    err_msg = error_data['error-message']
                    if err_msg == 'Entry not found':
                        print("Entry not found")
                    else:
                        print("Error: {}".format(str(api_response.error_message())))
                elif 'error-type' in error_data and error_data['error-type'] == 'application':
                    if 'error-tag' in error_data and error_data['error-tag'] == 'invalid-value':
                        print("Error: Application/CVL Failure {}".format(str(api_response.error_message())))
                    else:
                        print("Error: Application/CVL Failure {}".format(str(api_response.error_message())))
                else:
                    print("Error: {}".format(str(api_response.error_message())))
            except Exception as e:
                print("%Error: {}".format(str(e)))
    except Exception as e:
        print("%Error: {}".format(str(e)))

    return


if __name__ == '__main__':
    pipestr().write(sys.argv)
    run(sys.argv[1], sys.argv[2:])
