#!/bin/bash
ovs-ofctl add-flow ovsbr1 priority=1000,ip,in_port=pf0hpf,actions=output:p0
ovs-ofctl add-flow ovsbr1 priority=1000,ip,in_port=p0,ip_dst=10.10.4.2,actions=output:pf0hpf
ovs-ofctl add-flow ovsbr1 priority=0,actions=NORMAL


ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.0.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.1.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.2.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.3.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.4.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.5.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.6.2,actions=output:in_port
ovs-ofctl add-flow ovsbr1 priority=100,ip,in_port=p0,ip_dst=10.10.7.2,actions=output:in_port

ovs-ofctl add-flow ovsbr2 priority=1000,ip,in_port=pf1hpf,actions=output:p1
ovs-ofctl add-flow ovsbr2 priority=1000,ip,in_port=p1,ip_dst=10.10.5.2,actions=output:pf1hpf
sudo ovs-ofctl add-flow ovsbr2 priority=0,actions=NORMAL


ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.0.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.1.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.2.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.3.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.4.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.5.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.6.2,actions=output:in_port
ovs-ofctl add-flow ovsbr2 priority=100,ip,in_port=p1,ip_dst=10.10.7.2,actions=output:in_port