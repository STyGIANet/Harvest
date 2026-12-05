#!/bin/bash
sudo ovs-vsctl set Open_vSwitch . other_config:hw-offload=true
sudo ovs-vsctl set Open_vSwitch . other_config:tc-policy=skip_sw
sudo ovs-vsctl get Open_vSwitch . other_config
sleep 5
sudo devlink dev eswitch set pci/0000:03:00.0 mode switchdev
sleep 5
sudo devlink dev eswitch set pci/0000:03:00.1 mode switchdev