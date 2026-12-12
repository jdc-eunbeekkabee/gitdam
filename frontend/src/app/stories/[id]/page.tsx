import { Suspense } from "react";

import { StoryBook } from "@/components/StoryBook";

// cacheComponents가 켜져 있어 params는 Suspense 안에서 읽어야 한다.
export default function StoryPage({ params }: PageProps<"/stories/[id]">) {
  return (
    <main className="flex flex-1 flex-col items-center justify-center">
      <Suspense fallback={<p>불러오는 중…</p>}>
        {params.then(({ id }) => (
          <StoryBook storyId={id} />
        ))}
      </Suspense>
    </main>
  );
}
