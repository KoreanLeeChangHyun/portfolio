export interface Project {
  slug: string;
  number: string;
  kind: 'commerce' | 'assistant' | 'factory';
  category: string;
  title: string;
  subtitle: string;
  summary: string;
  status: string;
  role: string;
  tags: string[];
  overview: string;
  responsibilities: string[];
  scope: { title: string; description: string }[];
  publicNote: string;
  demoUrl?: string;
  codeUrl?: string;
}

export const githubUrl = 'https://github.com/KoreanLeeChangHyun';

export const projects: Project[] = [
  {
    slug: 'commerce-platform',
    number: '01',
    kind: 'commerce',
    category: 'BUSINESS SYSTEMS',
    title: '주문·커머스 플랫폼',
    subtitle: '고객의 주문부터 운영의 흐름까지.',
    summary: '앱의 로그인·상품·주문·결제·배송과 어드민, 외부 시스템 연동을 연결하는 실무 프로젝트입니다.',
    status: '실무 진행 중',
    role: 'PL급 역할로 참여',
    tags: ['앱', '어드민', '외부 연동'],
    overview: '고객이 사용하는 앱과 운영자가 사용하는 어드민, 외부 서비스가 함께 움직이는 커머스 시스템입니다. 실제 사업에서 PL급 역할로 참여하며 서비스의 전체 흐름을 다루고 있습니다.',
    responsibilities: ['실제 사업에서 PL급 역할로 프로젝트에 참여하고 있습니다.', '앱·어드민·외부 연동을 포함한 프로젝트 경험을 소개합니다.', '세부 담당 범위와 설계 의사결정은 공개 가능한 자료를 바탕으로 추가할 예정입니다.'],
    scope: [
      { title: '고객 앱', description: '로그인, 상품 탐색, 주문, 결제, 배송으로 이어지는 사용자 흐름.' },
      { title: '운영 어드민', description: '고객 앱과 연결되는 운영자의 관리 작업.' },
      { title: '외부 시스템 연동', description: '서비스 외부의 시스템과 연결되는 업무 흐름.' },
    ],
    publicNote: '실무 프로젝트는 익명으로 소개합니다. 화면은 구성 범위를 설명하는 예시이며 실제 서비스 화면이 아닙니다.',
  },
  {
    slug: 'shopping-assistant',
    number: '02',
    kind: 'assistant',
    category: 'AI EXPERIENCE',
    title: '쇼핑몰 AI 채팅 에이전트',
    subtitle: '쇼핑 경험을 대화로 연결합니다.',
    summary: '여러 업종의 쇼핑몰 채팅 에이전트를 개발한 경험을 바탕으로, 공개용 데모를 독립 구현할 예정입니다.',
    status: '공개 데모 구현 예정',
    role: '실무 에이전트 전체 개발',
    tags: ['쇼핑몰', 'AI 에이전트', '독립 구현'],
    overview: '가구·가전·의류 분야의 쇼핑몰 채팅 에이전트 개발 경험을 바탕으로 구성합니다. 실무에서 설계한 구조를 참고하고, 다른 프레임워크에서 코드를 새로 작성해 직접 체험할 수 있는 공개용 데모를 만들 계획입니다.',
    responsibilities: ['실무 쇼핑몰 채팅 에이전트의 전체 개발을 담당했습니다.', '실무 경험과 공개용 데모의 구현 범위를 구분해 소개합니다.', '공개용 코드는 별도의 프레임워크로 새로 작성할 예정입니다.'],
    scope: [
      { title: '채팅 인터페이스', description: '쇼핑몰에서 고객과 대화하는 에이전트의 사용자 경험.' },
      { title: '쇼핑몰과의 연결', description: '쇼핑몰의 기능과 데이터를 대화 경험으로 연결하는 구조.' },
      { title: '공개용 데모', description: '데모용 데이터와 연동을 사용해 별도로 구현할 체험 환경.' },
    ],
    publicNote: '실무 경험을 바탕으로 독립 구현할 공개용 데모입니다. 대화와 상품은 소개용 예시이며, 체험 서비스는 준비 중입니다.',
  },
  {
    slug: 'agent-factory',
    number: '03',
    kind: 'factory',
    category: 'DEVELOPER TOOLS',
    title: 'Agent Factory',
    subtitle: '개발의 흐름을 하나의 작업공간으로.',
    summary: 'Codex 플러그인, VS Code 확장, 웹 애플리케이션으로 구성된 에이전트 개발 작업공간입니다.',
    status: '개발 중 · 배포 예정',
    role: '개발 도구 설계·개발',
    tags: ['Codex plugin', 'VS Code extension', 'Web application'],
    overview: '에이전트 기반 개발 흐름을 더 명확하고 반복 가능하게 만드는 도구와 인터페이스를 개발하고 있습니다. 개발자가 사용하는 작업공간을 여러 환경에서 연결하고, 배포 후 직접 체험할 수 있도록 준비합니다.',
    responsibilities: ['에이전트 기반 개발 작업공간을 설계하고 개발합니다.', 'Codex 플러그인, VS Code 확장, 웹 애플리케이션으로 구성합니다.', '직접 체험할 수 있는 배포 환경을 준비할 예정입니다.'],
    scope: [
      { title: 'Codex 플러그인', description: '에이전트 기반 개발 작업을 위한 플러그인 환경.' },
      { title: 'VS Code 확장', description: '편집기에서 사용할 수 있는 개발 작업공간.' },
      { title: '웹 애플리케이션', description: '웹에서 프로젝트와 에이전트 작업 흐름을 다루는 인터페이스.' },
    ],
    publicNote: '아래 화면은 개발 작업공간을 소개하는 구성 예시입니다. 실제 제품 화면과 체험 링크는 공개 자료가 준비되는 대로 추가합니다.',
  },
];
