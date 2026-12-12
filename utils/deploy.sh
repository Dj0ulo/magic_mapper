#!/bin/sh
# Upload Magic Mapper and a config to /home/root/magic_mapper on the TV, then restart it.
# Usage: sh utils/deploy.sh <tv_host> [config]   ie sh utils/deploy.sh 192.168.1.50 examples/my_config.json
# Needs root SSH access to the TV (webOS Homebrew Channel).

if [ -z "$1" ]; then
    echo "Usage: sh $0 <tv_host> [config]"
    exit 1
fi
host="root@$1"
repo=$(cd "$(dirname "$0")/.." && pwd)
config=${2:-$repo/magic_mapper_config.json}
dir=/home/root/magic_mapper
init=/var/lib/webosbrew/init.d/start_magic_mapper

python3 -m json.tool "$config" > /dev/null || { echo "Invalid JSON in $config"; exit 1; }

# Stop before overwriting start_magic_mapper, its restart loop is running from that file
ssh -n "$host" "[ -x $init ] && $init stop; mkdir -p $dir" || exit 1
# -O: the TV's dropbear has no sftp-server
scp -O "$repo/magic_mapper.py" "$repo/rc6.py" "$repo/list_apps.py" "$host:$dir/" || exit 1
scp -O "$config" "$host:$dir/magic_mapper_config.json" || exit 1
scp -O "$repo/start_magic_mapper" "$host:$init" || exit 1
ssh -n "$host" "chmod +x $init && $init start && sleep 2 && tail -n 20 /tmp/magic_mapper.log"
