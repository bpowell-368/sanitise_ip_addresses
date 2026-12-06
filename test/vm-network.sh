#/bin/sh
sudo nft add table inet libvirt_inter_net
sudo nft 'add chain inet libvirt_inter_net forward { type filter hook forward priority -5; policy accept; }'
sudo nft add rule inet libvirt_inter_net forward iifname "virbr0" oifname "virbr1" accept
sudo nft add rule inet libvirt_inter_net forward iifname "virbr1" oifname "virbr0" accept
sudo nft 'add chain inet libvirt_inter_net postrouting { type nat hook postrouting priority -105; policy accept; }'
sudo nft add rule inet libvirt_inter_net postrouting ip saddr 192.168.122.0/24 ip daddr 192.168.123.0/24 return
sudo nft add rule inet libvirt_inter_net postrouting ip saddr 192.168.123.0/24 ip daddr 192.168.122.0/24 return
