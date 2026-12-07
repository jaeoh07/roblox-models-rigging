# 게임 몬스터 63종 · AI 리깅 파이프라인 (코덱스 기준)

게임용 데모 GLB 63종(Stage 1~10)을 **AI에게 리깅시키는 순서**를 정리한 문서형 사이트입니다. 사람이 Blender에서 본을 하나씩 심는 대신, 코덱스(Codex)에 모델을 주고 Blender 파이썬 스크립트를 만들게 해 63개를 한 번에 돌리고, 사람은 포즈 렌더 이미지를 보고 어색한 관절만 짚습니다.

- 사이트: https://jaeoh07.github.io/roblox-models-rigging/
- 저장소: https://github.com/jaeoh07/roblox-models-rigging (Pages는 `gh-pages` 브랜치에서 배포)
- 대상: 드라이브 `TalkFile_models_korean.zip` → `models_korean/stage1~stage10`의 `.glb` 63개 (SHA256 중복 0) — 전부 **1메시·1파츠·스킨 0개**인 정적 GLB
- 읽는 사람: 리깅·3D 애니메이션을 처음 보는 두 사람(코덱스 3만 원대 / 클로드 코드 구독)

## 분류 결과 (63종)

| 분류 | 기준 | 모델 수 | AI가 하는 일 |
| --- | --- | --- | --- |
| 리깅 필수 | 본 7개 이상 — 긴 몸통·여러 다리·촉수를 따라 본 체인이 없으면 실루엣이 살지 않는 모델 | 34 | 중심선을 따라 본 7~28개를 스크립트가 심고 자동 웨이트 |
| 부분 리깅 | 본 2~6개 또는 파츠 분리(Motor6D)로 해결되는 모델 | 25 | 꼬리·지느러미·턱·다리 몇 개만 심거나 껍데기를 나눔 |
| 코드만으로 | CFrame·Scale·사인파만으로 자연스러운 움직임이 나오는 모델 | 4 | Luau 코드만 생성 (불가사리·불꽃 성게·블롭피쉬·블룹) |

스테이지별: 1(5) · 2(5) · 3(5) · 4(6) · 5(6) · 6(6) · 7(7) · 8(7) · 9(7) · 10(9).

## 사이트 구성

**카탈로그**
- 상단: 컴팩트 헤더 + sticky 필터 탭(전체 / 리깅 필수 / 부분 리깅 / 코드만) + **Stage 1~10 칩** + 검색
- 카드: 모델 썸네일 · 분류 배지 · **Stage 배지** · 판단 이유 2줄 · 처리 방식 한 줄("본 11개 · 스크립트 자동")
- 상세 모달: 분류·Stage → AI 처리 메모 → **이 모델 복사용 프롬프트**(파일명·본 설계·출력 경로 자동) → 본 설계(스펙) → 스크립트가 하는 일 → 본 구조 → (코드 모델) Luau 예시

**가이드 (5단계 도식)**
1. **프로그램 깔기** — Blender · VS Code · Roblox Studio
2. **파일 넣기** — `models/`에 `stage1~stage10` 폴더째 넣기
3. **AI 켜고 프롬프트 넣기** — ① 구조 분석 + 본 심기 스크립트 ② 63종 한 번에 돌리기
4. **포즈 사진 보고 검수·수정** — 모델 1개씩 가벼운 세션
5. **스튜디오에 넣고 움직임 확인** — 3D Importer + AnimationController

접이식 보조: `rig_spec.json`, 증상별 수정 4개, 토큰 아끼는 3줄, FBX 내보내기 4개.

## 구성 파일

```
index.html            # 전체 사이트 (데이터·필터·모달·가이드 포함, 단일 파일)
images/*.webp         # 모델별 512×512 썸네일 63장 (영문 슬러그 파일명)
tools/models_src.json # 모델 63종 원본 표 (스테이지·이름·영문명·레시피·본 설계·이유)
tools/measure.json    # GLB 실측값 (트라이앵글·파츠·크기·SHA256)
tools/recipes.py      # 리깅 레시피 25종 (안내문·본 설계·단계·Luau 예시)
tools/build.py        # models_src + measure + recipes → index.html / models.json
tools/template.html   # 사이트 템플릿(CSS/도식/스크립트)
tools/models.json     # 빌드된 모델 63종 데이터
tools/analyze_models.py # GLB 63개 실측 → measure.json (파일명 복원 포함)
tools/render_thumbs.py  # Three.js 썸네일 렌더 → images/*.webp
tools/check_local.py    # Playwright 검증(로컬 서버 + 390/320/1280px)
```

`index.html`을 고칠 때는 `tools/build.py`를 실행하세요. 카드 본문과 통계(63종·34/25/4·907,322 tris)는 데이터에서 자동 계산됩니다.

## 파일 이름 복원 메모

zip 안의 한국어 파일명은 Mac에서 만들어진 탓에 **UTF-8(NFD) 바이트가 CP437 문자로 풀린 상태**로 들어 있습니다(`'게'` → `ßäÇßàª`). `tools/analyze_models.py`의 `korean_name()`이 이를 되돌려 원래 이름(`stage1-게.glb`)을 얻습니다. 사이트에 표시하는 파일명은 복원된 이름입니다.

## 검증

`tools/check_local.py`는 390px 모바일에서 카드 63장·이미지 63/63·분류 필터·Stage 필터·검색·모달·복사·가로 넘침·콘솔 에러를 확인하고, 1280px·320px도 함께 봅니다. 라이브 배포 후에는 같은 항목을 실제 URL에서 다시 확인합니다.

## 참고

- 63종 모두 트라이앵글이 0.9만~1.8만이라 데시메이트 없이 Roblox에 올릴 수 있습니다.
- 각 모델의 "본 구조"와 본 개수는 **권장 배치안**입니다(모델 전부 정적 메시라 실측 본이 없음). 단, `stage10-핏빛 레비아탄-애니메이션.glb`는 13본 리깅과 `Leviathan_Idle` 클립이 들어 있는 완성 예시입니다.
- 문서에 적은 모델·추론 단계 이름은 OpenAI Codex 문서(learn.chatgpt.com/codex/models)와 Claude Code 문서(code.claude.com/docs/en/model-config)를 2026-12-07에 확인한 값입니다. 플랜에 따라 쓸 수 있는 모델과 사용량이 다릅니다.
