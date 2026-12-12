#!/bin/sh
# Upload magic_mapper.py and a config to the TV, then restart Magic Mapper.
# Usage: sh utils/deploy.sh <tv_host> [config]   ie sh utils/deploy.sh 192.168.1.50 examples/my_config.json
# Needs root SSH access to the TV (webOS Homebrew Channel).

if [ -z "$1" ]; then
    echo "Usage: sh $0 <tv_host> [config]"
    exit 1
fi
host="root@$1"
repo=$(cd "$(dirname "$0")/.." && pwd)
config=${2:-$repo/magic_mapper_config.json}

python3 -m json.tool "$config" > /dev/null || { echo "Invalid JSON in $config"; exit 1; }

# -O: the TV's dropbear has no sftp-server
scp -O "$repo/magic_mapper.py" "$host:/home/root/magic_mapper.py" || exit 1
scp -O "$config" "$host:/home/root/magic_mapper_config.json" || exit 1
ssh -n "$host" "/var/lib/webosbrew/init.d/start_magic_mapper restart && sleep 2 && tail -n 20 /tmp/magic_mapper.log"
