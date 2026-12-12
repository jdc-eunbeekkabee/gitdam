# 전래동화 디자인 토큰

D안의 색상과 형태를 `tokens.css`에서 관리합니다. `app/globals.css`가 한 번 로드하므로 CSS Module이나 SVG에서 별도로 import할 필요가 없습니다. 현재는 라이트 테마만 지원하며 OS 다크 모드로 자동 전환하지 않습니다.

## 사용

```css
.card {
  background: var(--surface-input);
  color: var(--text-primary);
  padding: var(--space-6);
  border: var(--border-thin) solid var(--border-input);
  border-radius: var(--radius-small);
  font-family: var(--type-sans);
}
```

| 범주 | 주요 토큰 | 용도 |
| --- | --- | --- |
| 표면 | `--surface-page`, `--surface-input` | 한지 배경, 흰색 입력창 |
| 글자 | `--text-primary`, `--text-muted`, `--text-input` | 본문, 설명, 입력 텍스트 |
| 강조 | `--accent-primary`, `--accent-seal` | 갈색 강조, 붉은 낙관 |
| 포커스 | `--focus-outline`, `--shadow-focus` | 키보드 포커스 표시 |
| 서체 | `--type-sans`, `--type-serif`, `--type-mono` | UI, 동화 제목, 코드 |
| 크기 | `--text-xs`, `--text-sm`, `--text-base`, `--text-heading` | 12px, 14px, 16px, 반응형 제목 |
| 간격 | `--space-1` ~ `--space-30` | 선언된 4px 배수 값 사용 |
| 형태 | `--radius-small`, `--radius-input`, `--border-thin` | 작은 모서리, 캡슐형 입력, 테두리 |
| 레이아웃 | `--width-content`, `--size-header`, `--size-input` | 콘텐츠 최대 너비와 컨트롤 높이 |
| 레이어 | `--layer-scenery`, `--layer-content` | 배경과 콘텐츠 쌓임 순서 |
| 움직임 | `--duration-*`, `--ease-*`, `--opacity-scenery` | 피드백과 배경 애니메이션 |
| 픽셀 팔레트 | `--art-*` | SVG의 산, 집, 달 등 색상 |

## 규칙

- 색상은 역할에 맞는 토큰을 사용합니다. 새로운 역할이 필요할 때만 토큰을 추가합니다.
- 입력창이 페이지의 `--url-*` 설정에 의존하던 구조를 없앴습니다. 다른 화면에서도 같은 흰색 입력 스타일을 사용합니다.
- SVG 좌표, 애니메이션 이동 거리, 장식의 세부 치수는 해당 컴포넌트에 둡니다. 모든 숫자를 전역 토큰으로 만들지는 않습니다.
- CSS 변수는 미디어 쿼리 조건에서 사용할 수 없으므로 모바일 기준 `600px`은 각 CSS에 명시합니다.
- `prefers-reduced-motion: reduce`에서는 배경 애니메이션과 입력 전환 효과를 끕니다.
- 별도 폰트 다운로드 없이 기존 Geist와 시스템 명조 계열 폴백을 사용합니다. 한글 서체는 OS에 따라 다를 수 있습니다.

Tailwind에서는 `bg-background`, `text-foreground`, `bg-surface-input`, `text-muted`, `text-accent`, `border-input-border`, `font-sans`, `font-serif`, `font-mono`로 동일한 토큰을 참조할 수 있습니다. 이 매핑은 `app/globals.css`의 `@theme inline`에 정의합니다.
