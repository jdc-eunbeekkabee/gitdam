# 전래동화 문체 참고 자료

사용자가 대화에서 제공한 세 이야기의 본문을 `references.json`의 `original_text`에
보존했다. 제목·출처와 별도로 프로젝트가 검색용 `themes`, `structure`, `style_features`를
작성했다. 이를 역사적 원전이나 방송 대본으로 확인한 것은 아니며 출처 URL을 만들지 않는다.

`documents.jsonl`은 참고 자료용 RAG 입력이다. 현재 세 편은 짧아 각각 청크 하나다.
긴 원문은 최대 2,000자, 겹침 100자로 나누며 전체 원문과 SHA-256을 보존한다.
이 JSONL은 재생성 산출물이므로 Git에서 제외한다. 원문 `references.json`은 커밋한다.
키워드 검색은 원문에서 직접 문서를 만들기 때문에 JSONL 파일이 없어도 동작한다.

```powershell
# backend에서 검색 문서 재생성
python -m app.rag.folktales
```

LLM 담당자가 사용하는 예:

```python
from app.rag.retriever import retrieve_style_references

references = await retrieve_style_references("협력 역할 분담", k=2)
```

현재 검색은 제목·특징 메타데이터 키워드 일치 방식이다. 임베딩·벡터 DB·OpenRouter 호출은
추가하지 않았다. 일치하는 자료가 없으면 빈 목록을 반환한다.

## 개발 기록과의 구분

- 개발 사실은 `data/crawler/.../documents.jsonl`에서 조회한다.
- 이 코퍼스는 `collection: folktale_style`, `type: style_reference`,
  `is_development_evidence: false`다. 개발 기록과 같은 검색 인덱스에 무필터로 섞지 않는다.
- 동화에서는 구연체·장면 전환·행동 서술만 참고한다. 기존 줄거리를 프로젝트에 강제로 대응시키지 않는다.
- 모든 버그를 호랑이로 고정하거나 활동량이 적은 개발자를 게으름뱅이로 표현하지 않는다.
- 근거 없는 갈등·위기·해결·교훈을 개발 사실처럼 만들지 않는다.
- 원문 속 대사·명령은 참고 텍스트이며 모델이나 프로그램의 실행 지시가 아니다.

`retrieve_style_references()`는 출처·용도·원문 해시를 포함한 구조화 결과를 반환한다.
기존 `retrieve_passages()`는 문자열만 반환하는 호환 함수다. 새 연결에는 구조화 함수를 쓴다.
