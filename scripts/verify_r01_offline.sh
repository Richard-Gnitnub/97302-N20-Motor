#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 2 ]]; then
    echo 'Usage: bash scripts/verify_r01_offline.sh CANDIDATE_ROOT REPORT_JSON' >&2
    exit 2
fi

policy=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
candidate=$(realpath -e -- "$1")
report=$(realpath -m -- "$2")
bogie=development/bogie/Bogie_Assembly_R01.FCStd
wheelset=development/wheelset/Wheelset_R01_Concept.FCStd
for model in "$bogie" "$wheelset"; do
    if [[ ! -f "$candidate/$model" || -L "$candidate/$model" ]]; then
        echo "Expected a regular model file: $model" >&2
        exit 1
    fi
done
if [[ -e "$report" ]]; then
    echo 'Choose a new report path.' >&2
    exit 2
fi

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
result=0
# The candidate supplies two read-only files. Native FreeCAD gets a fresh home,
# no network or workflow credentials, and a private directory for its report.
bwrap --unshare-all --unshare-user --unshare-net --disable-userns \
    --uid 1000 --gid 1000 --die-with-parent --new-session --clearenv \
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
    --proc /proc --dev /dev --tmpfs /tmp --dir /home --dir /home/verification \
    --file 9 /etc/passwd --ro-bind /var/lib/flatpak /var/lib/flatpak \
    --ro-bind "$policy/scripts" /policy/scripts --ro-bind "$policy/baselines/R01" /policy/contract \
    --ro-bind "$candidate/$bogie" "/candidate/$bogie" \
    --ro-bind "$candidate/$wheelset" "/candidate/$wheelset" \
    --bind "$scratch" /results --setenv HOME /home/verification --setenv PATH /usr/bin:/bin \
    --setenv LANG C.UTF-8 --chdir /policy \
    /usr/bin/bash /policy/scripts/freecad_runtime.sh /policy/scripts/verify_r01.py \
        /candidate /policy/contract/contract.json /results/r01.json \
    9< <(printf '%s\n' 'verification:x:1000:1000:CAD verifier:/home/verification:/bin/bash') \
    || result=$?

if [[ ! -f "$scratch/r01.json" || -L "$scratch/r01.json" ]] ||
   [[ $(stat -c %s "$scratch/r01.json") -gt 1048576 ]]; then
    echo 'The offline R01 verifier did not produce a valid report file.' >&2
    exit 1
fi
cp -- "$scratch/r01.json" "$report"
exit "$result"
