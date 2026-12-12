import { Suspense } from "react";

import { StoryBook } from "@/feature/read-story";

// cacheComponents가 켜져 있어 params는 Suspense 안에서 읽어야 한다.
export default function StoryPage({ params }: PageProps<"/stories/[id]">) {
  return (
      <Suspense fallback={<p role="status" className="p-6 text-center">이야기를 펼치고 있어요…</p>}>
        {params.then(({ id }) => (
          <StoryBook key={id} storyId={id} />
        ))}
      </Suspense>
  );
}
