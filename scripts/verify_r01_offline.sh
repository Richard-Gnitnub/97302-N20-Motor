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
mkdir "$scratch/results"
image=
cleanup() {
    if [[ -n "$image" ]]; then docker image rm "$image" >/dev/null || true; fi
    rm -rf -- "$scratch"
}
trap cleanup EXIT

worker=(/usr/bin/bash /policy/scripts/freecad_runtime.sh /policy/scripts/verify_r01.py
    /candidate /policy/contract/contract.json /results/r01.json)

run_docker() {
    # The hosted runner restricts unprivileged network namespaces. Docker supplies
    # an offline namespace without changing the host kernel or AppArmor policy.
    local root="$scratch/root" uid gid
    uid=$(id -u)
    gid=$(id -g)
    mkdir -p "$root"/{usr,etc,tmp,home/verification,var/lib/flatpak,policy/scripts,policy/contract,results} \
        "$root/candidate/development/bogie" "$root/candidate/development/wheelset"
    ln -s usr/bin "$root/bin"
    ln -s usr/lib "$root/lib"
    ln -s usr/lib64 "$root/lib64"
    printf 'verification:x:%s:%s:CAD verifier:/home/verification:/bin/bash\n' "$uid" "$gid" > "$root/etc/passwd"
    image=$(tar -C "$root" -cf - . | docker image import -) || return

    docker run --rm --pull never --network none --read-only --cap-drop ALL \
        --security-opt no-new-privileges --user "$uid:$gid" --pids-limit 128 \
        --tmpfs /tmp:rw,exec,nosuid,nodev,mode=1777 \
        --tmpfs /home/verification:rw,nosuid,nodev,mode=1777 --workdir /policy \
        --env HOME=/home/verification --env PATH=/usr/bin:/bin --env LANG=C.UTF-8 \
        --mount type=bind,src=/usr,dst=/usr,readonly \
        --mount type=bind,src=/var/lib/flatpak,dst=/var/lib/flatpak,readonly \
        --mount "type=bind,src=$policy/scripts,dst=/policy/scripts,readonly" \
        --mount "type=bind,src=$policy/baselines/R01,dst=/policy/contract,readonly" \
        --mount "type=bind,src=$candidate/$bogie,dst=/candidate/$bogie,readonly" \
        --mount "type=bind,src=$candidate/$wheelset,dst=/candidate/$wheelset,readonly" \
        --mount "type=bind,src=$scratch/results,dst=/results" \
        "$image" "${worker[@]}"
}

run_bwrap() {
    bwrap --unshare-all --unshare-user --unshare-net --disable-userns \
        --uid 1000 --gid 1000 --die-with-parent --new-session --clearenv \
        --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
        --proc /proc --dev /dev --tmpfs /tmp --dir /home --dir /home/verification \
        --file 9 /etc/passwd --ro-bind /var/lib/flatpak /var/lib/flatpak \
        --ro-bind "$policy/scripts" /policy/scripts --ro-bind "$policy/baselines/R01" /policy/contract \
        --ro-bind "$candidate/$bogie" "/candidate/$bogie" \
        --ro-bind "$candidate/$wheelset" "/candidate/$wheelset" \
        --bind "$scratch/results" /results --setenv HOME /home/verification --setenv PATH /usr/bin:/bin \
        --setenv LANG C.UTF-8 --chdir /policy "${worker[@]}" \
        9< <(printf '%s\n' 'verification:x:1000:1000:CAD verifier:/home/verification:/bin/bash')
}

result=0
if [[ ${GITHUB_ACTIONS:-} == true ]]; then
    run_docker || result=$?
else
    run_bwrap || result=$?
fi

if [[ ! -f "$scratch/results/r01.json" || -L "$scratch/results/r01.json" ]] ||
   [[ $(stat -c %s "$scratch/results/r01.json") -gt 1048576 ]]; then
    echo 'The offline R01 verifier did not produce a valid report file.' >&2
    exit 1
fi
cp -- "$scratch/results/r01.json" "$report"
exit "$result"
