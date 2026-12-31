# 截图脚本公共函数（仅用于实验记录截图，不参与实验构建）
cd "$HOME/os-course/03-qemu-labs" || exit 1
G=$'\033[1;32m'; B=$'\033[1;34m'; N=$'\033[0m'
PS="${G}zct@shihui${N}:${B}~/os-course/03-qemu-labs${N}\$"
run() { printf '%s %s\n' "$PS" "$*"; eval "$@"; }
uart() { tr -d '\r' < "$1"; }
rdf() { aarch64-linux-gnu-readelf "$@"; }
astrings() { aarch64-linux-gnu-strings "$@"; }
sym() { aarch64-linux-gnu-readelf -sW "$1" | grep -E "$2"; }
gdbp() { grep -A7 "$1" "$2" | sed 's#/home/zct/os-course/03-qemu-labs/##'; }
# 把超长行缩略为 "前缀<长度 chars>"，便于在终端截图里显示
shortuart() {
    tr -d '\r' < "$1" | awk 'length($0)>80 { printf "%s<%d chars>\n", substr($0,1,12), length($0)-12; next } { print }'
}
READY_DIR="/mnt/c/Users/37926/Desktop/project/计算机学习/操作系统/2026年重庆大学操作系统大作业-学生资料/实验记录/截图脚本/ready"
REC="$HOME/os-course/records"
shot_done() {
    mkdir -p "$READY_DIR"
    touch "$READY_DIR/$1.flag"
    [ -n "$SHOT_DRY" ] && return
    sleep 90
}
