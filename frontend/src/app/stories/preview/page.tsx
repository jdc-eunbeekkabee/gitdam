import type { Story } from "@/entities/story";
import { StoryReader } from "@/feature/read-story";

const exampleStory: Story = {
  id: "image-preview",
  repo: "gitdam/our-first-story",
  status: "ready",
  title: "작은 도깨비의 커밋 두루마리",
  chapters: [],
  pages: [
    { src: "/mock/storybook/cover.svg", alt: "표지. 작은 도깨비의 커밋 두루마리. 보름달 아래 초가집과 소나무.", density: "hard" },
    { src: "/mock/storybook/01.svg", alt: "첫 번째 발자국. 기록을 좋아하는 도깨비가 빈 두루마리에 작은 집을 그리며 첫 이야기를 시작합니다." },
    { src: "/mock/storybook/02.svg", alt: "달빛 아래 약속. 작은 기록도 잊히지 않게 하겠다며 첫 커밋에 도장을 찍습니다." },
    { src: "/mock/storybook/03.svg", alt: "끊어진 다리를 건너. 비바람에 무너진 다리를 고치기 위해 옛 기록을 살펴봅니다." },
    { src: "/mock/storybook/04.svg", alt: "함께 밝힌 세 개의 등불. 작은 수정들이 모여 마을의 밤이 환해집니다." },
    { src: "/mock/storybook/05.svg", alt: "서로 다른 손길. 나무를 심고 울타리를 고치며 모두의 이야기를 만들어 갑니다." },
    { src: "/mock/storybook/06.svg", alt: "아직 펼치지 않은 이야기. 도깨비가 새 장을 펼치며 내일의 커밋을 기다립니다." },
    { src: "/mock/storybook/back.svg", alt: "뒤표지. 그리고 이야기는 계속됩니다.", density: "hard" },
  ],
};

export default function StoryPreviewPage() {
  return <StoryReader story={exampleStory} preview />;
}
