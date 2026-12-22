# 포트폴리오

`lchserver.com`에서 운영하는 개인 포트폴리오 사이트입니다. 아래 명령은 이 폴더(`portfolio/`)에서 실행합니다.

## 구조

- `site/`: Astro 페이지·공통 컴포넌트·스타일·프로젝트 데이터. 경로는 `astro.config.mjs`에서 등록합니다.
- `site/projects.ts`: 세 프로젝트의 소개·역할·진행 상태·공개 링크.
- `scripts/`: 링크 검사·파일 미리보기 생성.
- `tests/`: 링크 검사 테스트.
- `../docs/artifact/portfolio-frame/build/`: 정적 배포 결과물.
- `../docs/artifact/portfolio-frame/preview/`: CSS를 포함해 파일로 열 수 있는 미리보기.

## 로컬 개발과 확인

- Node.js 22.12 이상과 Python 3가 필요합니다. Astro·TypeScript·Tailwind CSS를 사용합니다.

```bash
npm ci
npm run dev
```

```bash
npm run check
npm run build
npm run check:links
npm run preview
python3 -B -m unittest tests/site_links/test_check_site_links.py
```

- `npm run build`는 정적 사이트와 파일 미리보기를 생성합니다. `../docs/artifact/portfolio-frame/preview/index.html`을 열면 서버 없이 메인·상세 페이지를 둘러볼 수 있습니다.
- 메인(`/`)과 프로젝트 상세(`/projects/commerce-platform/`, `/projects/shopping-assistant/`, `/projects/agent-factory/`), `404.html`을 생성합니다.
- 프로젝트 시각 자료는 소개용 구성 예시입니다. 실무 프로젝트의 고객사명·회사 코드를 담지 않습니다.
- 실제 화면·기술·성과는 확인된 공개 자료로 추가합니다. 체험·코드 주소는 `site/projects.ts`의 `demoUrl`·`codeUrl`에 실제 주소가 준비된 뒤 지정합니다.
- 배포 방법은 [`../server/README.md`](../server/README.md)에 있습니다.
