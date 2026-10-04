export interface Project {
  slug: string;
  number: string;
  kind: 'commerce' | 'assistant' | 'factory';
  category: string;
  title: string;
  subtitle: string;
  summary: string;
  cardSummary: string;
  status: string;
  role: string;
  tags: string[];
  overview: string;
  responsibilities: string[];
  scope: { title: string; description: string }[];
  publicNote: string;
  installUrl?: string;
  demoUrl?: string;
  codeUrl?: string;
}

export const githubUrl = 'https://github.com/KoreanLeeChangHyun';

export const projects: Project[] = [
  {
    slug: 'agent-factory',
    number: '01',
    kind: 'factory',
    category: 'DEVELOPMENT & DEPLOYMENT',
    title: '개발 배포 플랫폼',
    subtitle: 'Agent Factory — 개발부터 배포까지 하나의 흐름으로.',
    summary: 'Agent Factory는 에이전트를 활용해 개발부터 배포까지 연결하는 플랫폼입니다. Codex 플러그인, VS Code 확장과 웹 애플리케이션으로 구성됩니다.',
    cardSummary: 'Agent Factory. 에이전트로 개발부터 배포까지 연결하는 플랫폼.',
    status: '배포 완료',
    role: '단독 개발',
    tags: ['Codex plugin', 'VS Code extension', 'Web application'],
    overview: 'Agent Factory는 에이전트를 활용해 개발부터 배포까지 연결하는 플랫폼입니다. Codex 플러그인, VS Code 확장과 웹 애플리케이션으로 구성되며, VS Code 확장은 Marketplace에서 설치할 수 있습니다.',
    responsibilities: ['Agent Factory를 단독으로 설계하고 개발합니다.', 'Codex 플러그인, VS Code 확장, 웹 애플리케이션으로 구성합니다.', 'VS Code 확장을 Marketplace에 공개 배포했습니다.'],
    scope: [
      { title: 'Codex 플러그인', description: '에이전트 기반 개발 작업을 위한 플러그인 환경.' },
      { title: 'VS Code 확장', description: '편집기에서 사용할 수 있는 개발 작업공간.' },
      { title: '웹 애플리케이션', description: '웹에서 프로젝트와 에이전트 작업 흐름을 다루는 인터페이스.' },
    ],
    publicNote: '아래 화면은 개발·배포 플랫폼의 작업 흐름을 소개하는 구성 예시입니다. VS Code 확장은 Marketplace에서 설치할 수 있습니다.',
    installUrl: 'https://marketplace.visualstudio.com/items?itemName=agent-factory.agent-factory-main-chat',
  },
  {
    slug: 'commerce-platform',
    number: '02',
    kind: 'commerce',
    category: 'BUSINESS SYSTEMS',
    title: '주문 커머스 플랫폼',
    subtitle: '고객의 주문부터 운영의 흐름까지.',
    summary: '앱의 로그인·상품·주문·결제·배송과 어드민, 외부 시스템 연동을 연결하는 실무 프로젝트입니다.',
    cardSummary: '고객 앱, 운영 어드민과 외부 연동을 연결하는 실무 서비스.',
    status: '실무 진행 중',
    role: '프로젝트 리더 및 백엔드 개발',
    tags: ['앱', '어드민', '외부 연동'],
    overview: '고객이 사용하는 앱과 운영자가 사용하는 어드민, 외부 서비스가 함께 움직이는 커머스 시스템입니다. 실제 사업에서 프로젝트 리더 및 백엔드 개발을 담당하며 서비스의 전체 흐름을 다루고 있습니다.',
    responsibilities: ['실제 사업에서 프로젝트 리더 및 백엔드 개발을 담당하고 있습니다.', '앱·어드민·외부 연동을 포함한 프로젝트 경험을 소개합니다.', '세부 담당 범위와 설계 의사결정은 공개 가능한 자료를 바탕으로 추가할 예정입니다.'],
    scope: [
      { title: '고객 앱', description: '로그인, 상품 탐색, 주문, 결제, 배송으로 이어지는 사용자 흐름.' },
      { title: '운영 어드민', description: '고객 앱과 연결되는 운영자의 관리 작업.' },
      { title: '외부 시스템 연동', description: '서비스 외부의 시스템과 연결되는 업무 흐름.' },
    ],
    publicNote: '실무 프로젝트는 익명으로 소개합니다. 화면은 구성 범위를 설명하는 예시이며 실제 서비스 화면이 아닙니다.',
  },
  {
    slug: 'shopping-assistant',
    number: '03',
    kind: 'assistant',
    category: 'AI EXPERIENCE',
    title: '쇼핑몰 AI 에이전트',
    subtitle: '쇼핑 경험을 대화로 연결합니다.',
    summary: '여러 업종의 쇼핑몰 채팅 에이전트를 개발한 경험을 바탕으로, 공개용 데모를 독립 구현할 예정입니다.',
    cardSummary: '실무 개발 경험을 바탕으로 독립 구현할 쇼핑 에이전트.',
    status: '공개 데모 구현 예정',
    role: '메인 설계 및 개발 · 2인 프로젝트',
    tags: ['쇼핑몰', 'AI 에이전트', '독립 구현'],
    overview: '가구·가전·의류 분야의 쇼핑몰 채팅 에이전트 개발 경험을 바탕으로 구성합니다. 2인 프로젝트에서 메인 설계 및 개발을 담당했습니다. 실무에서 설계한 구조를 참고하고, 다른 프레임워크에서 코드를 새로 작성해 직접 체험할 수 있는 공개용 데모를 만들 계획입니다.',
    responsibilities: ['2인 프로젝트에서 쇼핑몰 AI 에이전트의 메인 설계 및 개발을 담당했습니다.', '실무 경험과 공개용 데모의 구현 범위를 구분해 소개합니다.', '공개용 코드는 별도의 프레임워크로 새로 작성할 예정입니다.'],
    scope: [
      { title: '채팅 인터페이스', description: '쇼핑몰에서 고객과 대화하는 에이전트의 사용자 경험.' },
      { title: '쇼핑몰과의 연결', description: '쇼핑몰의 기능과 데이터를 대화 경험으로 연결하는 구조.' },
      { title: '공개용 데모', description: '데모용 데이터와 연동을 사용해 별도로 구현할 체험 환경.' },
    ],
    publicNote: '실무 경험을 바탕으로 독립 구현할 공개용 데모입니다. 대화와 상품은 소개용 예시이며, 체험 서비스는 준비 중입니다.',
  },
];
