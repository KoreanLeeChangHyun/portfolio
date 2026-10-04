#!/usr/bin/env bash
# 포트폴리오 사이트(Astro)를 로컬에서 실행합니다.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

REQUIRED_NODE="22.12.0"

usage() {
  cat <<'EOF'
사용법: ./run.sh [명령] [추가 인자...]

명령:
  dev      개발 서버 실행 (기본값, http://localhost:4321/)
  build    정적 사이트 빌드 (astro build + 미리보기 내보내기)
  preview  빌드 후 빌드 결과 미리보기 서버 실행
  check    astro check 실행
  -h, --help  이 도움말 출력

추가 인자는 astro에 그대로 전달됩니다. 예:
  ./run.sh dev --host --port 3000
  ./run.sh preview --port 8080
EOF
}

die() {
  echo "오류: $*" >&2
  exit 1
}

check_node() {
  command -v node >/dev/null 2>&1 || die "node를 찾을 수 없습니다. Node.js ${REQUIRED_NODE} 이상을 설치해 주십시오."
  command -v npm >/dev/null 2>&1 || die "npm을 찾을 수 없습니다. Node.js와 함께 npm을 설치해 주십시오."
  local current
  current="$(node -p 'process.versions.node')"
  local IFS=.
  # shellcheck disable=SC2206
  local cur=($current) req=($REQUIRED_NODE)
  local i
  for i in 0 1 2; do
    if (( ${cur[i]:-0} > ${req[i]:-0} )); then return 0; fi
    if (( ${cur[i]:-0} < ${req[i]:-0} )); then
      die "Node.js ${REQUIRED_NODE} 이상이 필요합니다 (현재: ${current})."
    fi
  done
}

install_deps() {
  if [[ -f package-lock.json ]]; then
    if [[ ! -d node_modules || package-lock.json -nt node_modules/.package-lock.json ]]; then
      echo "의존성을 설치합니다 (npm ci)..."
      npm ci
    fi
  elif [[ ! -d node_modules ]]; then
    echo "의존성을 설치합니다 (npm install)..."
    npm install
  fi
}

cmd="dev"
if [[ $# -gt 0 ]]; then
  case "$1" in
    -h|--help) usage; exit 0 ;;
    dev|build|preview|check) cmd="$1"; shift ;;
    -*) ;; # 명령 없이 옵션만 주면 dev로 전달
    *) usage >&2; die "알 수 없는 명령입니다: $1" ;;
  esac
fi

check_node
install_deps

case "$cmd" in
  dev)
    echo "개발 서버를 시작합니다. 기본 주소: http://localhost:4321/ (종료: Ctrl+C)"
    exec npm run dev -- "$@"
    ;;
  build)
    # npm run build는 인자를 마지막 명령(python)에 붙이므로 astro build에 직접 전달합니다.
    npx --no-install astro build "$@"
    exec python3 -B scripts/export_portfolio_preview.py
    ;;
  preview)
    npm run build
    echo "미리보기 서버를 시작합니다. 기본 주소: http://localhost:4321/ (종료: Ctrl+C)"
    exec npm run preview -- "$@"
    ;;
  check)
    exec npm run check -- "$@"
    ;;
esac
