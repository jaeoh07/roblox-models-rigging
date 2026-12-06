# -*- coding: utf-8 -*-
"""models.json + 리깅 레시피 → index.html 한 파일로 빌드."""
import json, re

models = json.load(open('tools/models.json', encoding='utf-8'))

K = '<span class="kbd">%s</span>'
C = '<code>%s</code>'

def kb(k): return K % k
def cd(c): return C % c

# ─────────────────────────────────────────────
# 모델 → 레시피 매핑
RECIPE_OF = {
    '고스트 사이렌': 'humanoid',
    '고스트 플레시오사우루스': 'plesiosaur',
    '고스트 히드라': 'longneck',
    '긴몸 모레이': 'eel', '바다뱀': 'eel', '산갈치': 'eel', '크리스탈 모레이': 'eel',
    '만타레이': 'ray', '아머드 레이': 'ray',
    '볼캐닉 옥토퍼스': 'octopus', '아머드 옥토퍼스': 'octopus',
    '아이스 스퀴드': 'squid', '크리스탈 스퀴드': 'squid',
    '크림슨 리바이어던': 'quadruped',
    '고스트 메갈로돈': 'shark', '라바 둔클레오스테우스': 'shark', '라바 샤크': 'shark',
    '아머드 샤크': 'shark', '아이스 샤크': 'shark', '크리스탈 샤크': 'shark',
    '크림슨 샤크': 'shark', '톱상어': 'shark',
    '라바 돌핀': 'cetacean', '아이스 나르왈': 'cetacean', '크리스탈 웨일': 'cetacean', '템플 웨일': 'cetacean',
    '스콜피언피시': 'fish', '스트라이프 피시': 'fish', '아귀': 'fish', '아머드 피시': 'fish',
    '아이스 피시': 'fish', '참치': 'fish', '컬러풀 피시 펫': 'fish', '코럴 선피시': 'fish',
    '크리스탈 소드피시': 'fish', '피라냐': 'fish', '흰동가리 펫': 'fish',
    '광어': 'flatfish', '해마': 'seahorse',
    '고스트 킹크랩': 'crab', '아머드 크랩': 'crab', '크랩': 'crab',
    '라바 랍스터': 'crustacean', '새우': 'crustacean', '크리스탈 이소포드': 'crustacean',
    '고스트 젤리피시': 'jelly', '리파인드 젤리피시': 'jelly',
    '바다거북': 'turtle',
    '스노우 씰': 'seal', '아이스 월러스': 'seal',
    '클리오네': 'pteropod',
    '조개 펫': 'shell',
    '크림슨 요르문간드': 'jormungandr',
    '고블린 상어 펫': 'goblinshark',
}

# 본 총 개수(루트 제외, 본 구조 문자열 기준)
TOTAL = {
    '고스트 사이렌': 26, '고스트 플레시오사우루스': 19, '고스트 히드라': 14, '긴몸 모레이': 9,
    '만타레이': 11, '바다뱀': 9, '볼캐닉 옥토퍼스': 26, '산갈치': 18, '아머드 레이': 12,
    '아머드 옥토퍼스': 25, '아이스 스퀴드': 28, '크리스탈 모레이': 9, '크리스탈 스퀴드': 28,
    '크림슨 리바이어던': 23, '고스트 메갈로돈': 4, '고스트 젤리피시': 9, '고스트 킹크랩': 10,
    '광어': 5, '라바 돌핀': 4, '라바 둔클레오스테우스': 4, '라바 랍스터': 7, '라바 샤크': 5,
    '리파인드 젤리피시': 6, '바다거북': 8, '새우': 8, '스노우 씰': 6, '스콜피언피시': 12,
    '스트라이프 피시': 4, '아귀': 3, '아머드 샤크': 5, '아머드 크랩': 8, '아머드 피시': 4,
    '아이스 나르왈': 4, '아이스 샤크': 5, '아이스 월러스': 6, '아이스 피시': 4, '조개 펫': 2,
    '참치': 5, '컬러풀 피시 펫': 3, '코럴 선피시': 7, '크랩': 8, '크리스탈 샤크': 5,
    '크리스탈 소드피시': 5, '크리스탈 웨일': 4, '크리스탈 이소포드': 9, '크림슨 샤크': 5,
    '클리오네': 5, '템플 웨일': 4, '톱상어': 5, '피라냐': 3, '해마': 3, '흰동가리 펫': 4,
    '크림슨 요르문간드': 23, '고블린 상어 펫': 6,
}

JOIN_STEP = ('조각이 40개를 넘으니 먼저 정리합니다. Edit Mode에서 %s로 전체 선택 → %s로 하나로 합치고, '
             '턱·집게·지느러미처럼 따로 움직일 파츠만 남겨 둡니다.' % (kb('A'), kb('Ctrl') + '+' + kb('J')))

RIG = {
# ── 1. 인간형 상반신 ─────────────────────────────
'humanoid': dict(
  ai='부분 참고 가능 — 상체가 인간형이라 Mixamo 자동 리깅을 상체만 참고할 수 있습니다. 다만 머리 지느러미·팔 지느러미·꼬리 촉수는 AI가 인식하지 못하니 직접 심어야 합니다.',
  short='Blender 본 {total}개',
  how='몸통 3본 + 목·머리 2본 + 머리 지느러미 3줄×3본 + 팔 지느러미 2×2본 + 꼬리 촉수 4줄×2본, 약 {total}본. 사람처럼 서 있는 모델이라 상체는 Mixamo 결과를 참고하고 흐르는 부분만 직접 심는 게 빠릅니다.',
  steps=[
    'glTF로 임포트한 뒤 Object Mode에서 %s → All Transforms. 상체가 위로 서 있는지 확인하고, 누워 있으면 %s로 세웁니다.' % (kb('Ctrl')+'+'+kb('A'), kb('R')),
    '%s → %s로 뼈대를 추가하고 %s으로 Edit Mode. 골반에 Root, 위로 %s를 세 번 눌러 Spine1·Spine2·Spine3, 이어 Neck·Head를 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '어깨에서 Arm_L을 뽑고 %s로 Forearm_L까지 연장. %s로 복제한 뒤 %s로 미러링해 _R을 만듭니다.' % (kb('E'), kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '머리 본에서 %s로 머리카락 지느러미 3줄×3본, 뿌리에서 꼬리 촉수 4줄×2본을 연장합니다. 본은 메시 안쪽에, 흐르는 방향을 따라 배치하세요.' % kb('E'),
    '메시 → Armature 순으로 선택하고 %s → With Automatic Weights. 촉수가 몸통에 끌려오면 Weight Paint에서 몸통 본 웨이트를 0으로 지웁니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 지느러미 30°·촉수 20°로 흔들어 관절이 찢어지지 않는지 확인. FBX로 내보낼 때 Scale 0.01, Add Leaf Bones 해제.',
    'Studio 3D Importer로 업로드 → AnimationController + Animator → Animation Editor에서 Float·Idle 클립을 만듭니다.',
  ]),

# ── 2. 긴 목 + 물갈퀴 ─────────────────────────────
'plesiosaur': dict(
  ai='비추천 — 수장룡은 네 발과 긴 목 구조가 인간형과 달라 자동 리깅이 뼈를 못 잡습니다. 목 4본을 직접 심는 편이 훨씬 정확합니다.',
  short='Blender 본 {total}개',
  how='척추 4본 + 목 4본 + 꼬리 3본 + 물갈퀴 4개(각 2본) = {total}본. 목이 S자를 그리려면 목에 최소 4본이 필요합니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 모델이 +Z를 향하는지 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s, %s → Edit Mode. 꼬리 끝에 Root를 놓고 %s로 몸통을 따라 4본, 목을 따라 4본, 꼬리를 3본 연장합니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '목 본 4개는 곡선을 따라 head가 앞 본의 tail에 붙게 %s+클릭으로 스냅. 목을 곧게 뽑으면 S자 자세가 안 나옵니다.' % kb('Ctrl'),
    '물갈퀴 4개는 뿌리에서 2본씩. _FL·_FR·_BL·_BR로 이름 붙이고 반대쪽은 %s 복제 → %s 미러.' % (kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 선택 후 %s → With Automatic Weights. 물갈퀴가 몸통에 끌리면 Weight Paint에서 해당 본만 남깁니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 목을 8자로 굽혀 보고, 물갈퀴를 25° 정도 젓는 동작을 확인한 뒤 FBX 내보내기(Scale 0.01).',
    'Studio에서 AnimationController + Animator를 붙여 Swim 클립을 저장합니다.',
  ]),

# ── 3. 긴 목 히드라 ───────────────────────────────
'longneck': dict(
  ai='비추천 — 목이 S자로 선 용 구조는 인간형 골격 매칭이 안 됩니다. 척추 8본 + 목 3본을 손으로 심으면 10분이면 끝납니다.',
  short='Blender 본 {total}개',
  how='척추 8본 + 목 3본 + 턱 1본 + 꼬리 2본 = {total}본. 목이 실루엣의 전부라 목 본 간격을 고르게 넣는 게 핵심입니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s로 몸통을 따라 8본(Root → Spine1~8)을 뽑습니다. 몸통이 휘어 있으면 곡선을 따라가며 %s로 연장.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('E'), kb('E')),
    '세워진 목을 따라 3본(Neck1~3), 머리 끝에서 턱 관절에 Jaw 1본을 따로 뽑고 Parent를 Neck3로 지정합니다.',
    '꼬리 2본을 마지막 척추에서 연장합니다. 전체 본이 메시 안쪽에 있는지 Wireframe(%s → Wireframe)으로 확인.' % kb('Z'),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 목 경계가 뭉개지면 Weight Paint에서 Neck 본 위주로 다시 칠합니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 목을 좌우로 천천히 흔들고 머리를 살짝 끄덕여 봅니다. FBX(Scale 0.01, Add Leaf Bones 해제)로 내보내기.',
    'Studio에서 AnimationController + Animator → Idle·Roar 클립.',
  ]),

# ── 4. 뱀·장어형 ─────────────────────────────────
'eel': dict(
  ai='비추천 — 뱀·장어형은 자동 리깅이 인간형 팔·다리를 찾지 못해 실패하거나 엉뚱한 본이 박힙니다. 몸통을 따라 본을 손으로 심는 편이 10분 더 걸리지만 결과는 훨씬 정확합니다.',
  short='Blender 본 {total}개',
  how='Root에서 몸통을 따라 6~8본 + 꼬리 2본 + 턱 1본(있으면) = {total}본. 긴 몸통은 2~4스터드마다 본 1개가 적당합니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 모델이 놓인 축을 확인해 몸통이 길게 뻗은 방향을 파악합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '{join}',
    '%s → %s로 뼈대 추가 → %s → Edit Mode. 꼬리 끝에 Root를 두고 몸통을 따라 %s를 6~8번 눌러 Spine1…Spine8을 뽑습니다. 각 본의 head는 앞 본의 tail에 %s+클릭으로 붙입니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E'), kb('Ctrl')),
    '턱이 있는 모델은 턱 관절에 Jaw 1본을 따로 뽑고 Parent를 Spine1로 지정. 없으면 건너뜁니다.',
    '메시 → Armature 순으로 선택(%s+클릭) → %s → With Automatic Weights. 자동 웨이트가 몸통 전체를 한 본에 몰아주면 Weight Paint에서 본별로 0.2~0.4씩 나눠 칠합니다.' % (kb('Shift'), kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 본을 15~20°씩 번갈아 돌려 S자 유영이 되는지 확인합니다. 이 움직임이 이 모델의 전부입니다.',
    'FBX로 내보내기(Scale 0.01, Add Leaf Bones 해제, Limit to Selected) → Studio 3D Importer → AnimationController + Animator → Swim 클립 저장.',
  ]),

# ── 5. 가오리형 ───────────────────────────────────
'ray': dict(
  ai='비추천 — 넓은 날개를 가진 가오리는 인간형 골격과 전혀 달라 자동 리깅이 날개를 잡지 못합니다. 날개 4본씩을 직접 심는 게 정답입니다.',
  short='Blender 본 {total}개',
  how='날개 좌우 4본씩 + 꼬리 3본 + 몸통 1본 = {total}본. 날개는 뿌리에서 끝으로 갈수록 본을 짧게 넣어야 물결이 자연스럽습니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 날개가 좌우로 펼쳐진 방향(X축)을 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '{join}',
    '%s → %s → %s → 몸통 가운데에 Root, 날개 뿌리에서 바깥으로 %s를 4번 눌러 Wing_L 4본을 뽑습니다. 끝으로 갈수록 본 길이를 줄입니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '%s 복제 → %s 미러로 Wing_R 4본을 만들고, 꼬리에도 3본을 연장합니다.' % (kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 날개 끝이 몸통에 끌리면 Weight Paint에서 해당 날개 본만 1.0으로 칠합니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 날개를 위아래로 20~30° 펄럭여 파도가 몸 끝까지 이어지는지 확인.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Glide 클립.',
  ]),

# ── 6. 문어형 ─────────────────────────────────────
'octopus': dict(
  ai='비추천 — 다리 8개가 인간형 팔 구조와 달라 자동 리깅이 붙이지 못합니다. 다리마다 3본을 손으로 심거나, 다리를 파츠로 떼어 Motor6D로 돌리는 게 현실적입니다.',
  short='본 25개 또는 파츠 분리',
  how='몸통 1~2본 + 다리 8개 × 3본 = {total}본. 조각이 많은 모델이라 먼저 %s로 합치되, 다리 경계는 웨이트로 나눠야 합니다.' % (kb('Ctrl')+'+'+kb('J')),
  steps=[
    'glTF 임포트 → %s → All Transforms. 다리가 8방향으로 뻗은 것을 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '{join}',
    '%s → %s → %s → 몸통 가운데에 Root와 Body. 다리 뿌리에서 바깥으로 %s를 두 번 눌러 3본씩, 8개 다리를 모두 뽑습니다(이름은 Arm1_A/B/C …).' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 다리끼리 웨이트가 섞이면 Weight Paint에서 다리별로 색을 나눠 칠합니다(가장 오래 걸리는 단계).' % (kb('Ctrl')+'+'+kb('P')),
    '팔이 부담되면 대안: Edit Mode에서 다리 면을 선택해 %s → Selection으로 떼고, Studio에서 Motor6D로 몸통에 연결한 뒤 코드로 흔듭니다(가이드 B-2).' % kb('P'),
    'Pose Mode에서 다리를 시계 방향으로 차례로 말아 올리는 동작을 확인. FBX(Scale 0.01)로 내보내기.',
    'Studio에서 AnimationController + Animator → Swim·Grab 클립.',
  ]),

# ── 7. 오징어형 ───────────────────────────────────
'squid': dict(
  ai='비추천 — 망토와 다리 8개는 인간형 골격으로 잡히지 않습니다. 망토 2본 + 다리 3본씩을 직접 심는 게 정확합니다.',
  short='Blender 본 {total}개',
  how='망토 2본 + 다리 8개 × 3본 + 지느러미 2본 = {total}본. 망토는 통째로, 다리는 뿌리·중간·끝 3본으로 나눕니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 망토(몸통)가 위로 솟은 방향을 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 망토 끝에 Root, 아래로 %s를 눌러 Body1·Body2 두 본을 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '다리 8개는 뿌리에서 %s를 두 번씩 눌러 3본으로, 좌우 대칭은 %s 복제 → %s 미러를 씁니다.' % (kb('E'), kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 다리 사이 웨이트가 번지면 Weight Paint에서 다리별로 분리합니다.' % (kb('Ctrl')+'+'+kb('P')),
    '지느러미 2본을 망토 옆에 붙이고, Pose Mode에서 다리를 안쪽으로 말아 보며 관절이 뭉개지지 않는지 확인.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Jet(빠른 수축·이완) 클립.',
  ]),

# ── 8. 네발 도마뱀형 ──────────────────────────────
'quadruped': dict(
  ai='비추천 — 네 발 짐승은 Mixamo가 붙일 수 있지만 꼬리·날개 지느러미는 놓칩니다. 이 모델은 한 덩어리 메시라 직접 심는 게 안전합니다.',
  short='Blender 본 {total}개',
  how='척추 7본 + 목 2본 + 꼬리 2본 + 다리 4개(각 3본) = {total}본. 네 발이 한 메시라 다리 본을 따로 심어야 걷는 느낌이 납니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 모델이 어느 방향을 정면으로 보는지 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 골반에 Root, 몸통을 따라 7본, 목 2본, 꼬리 2본을 %s로 연장합니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '다리 4개는 어깨·골반에서 내려가며 3본씩(Upper·Lower·Foot). %s 복제 + %s 미러로 반대편을 만듭니다.' % (kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 다리 사이 웨이트가 섞이면 Weight Paint에서 다리별로 분리합니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 다리를 번갈아 들어 걷는 자세가 되는지 확인. 발이 몸통에 끌리면 해당 다리 본 웨이트만 남깁니다.',
    'FBX(Scale 0.01, Add Leaf Bones 해제) → Studio 3D Importer → AnimationController + Animator → Walk·Idle 클립.',
  ]),

# ── 9. 상어형 ─────────────────────────────────────
'shark': dict(
  ai='비추천 — 상어는 꼬리 2본 + 턱 1본이면 끝나는데, 자동 리깅은 30분을 돌려도 엉뚱한 결과가 나옵니다. 손으로 심는 쪽이 훨씬 빠릅니다.',
  short='Blender 본 {total}개',
  how='Body → Tail1 → Tail2(또는 Tail3) + 턱 1본 + 가슴지느러미 좌우 1본씩 = {total}본. 이 정도면 상어 유영은 충분합니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 머리가 향한 방향과 꼬리 위치를 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통 가운데에 Root, 꼬리 쪽으로 %s를 눌러 Body → Tail1 → Tail2 순서로 3~4본을 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '턱 관절(입이 벌어지는 지점)에 Jaw 1본을 따로 뽑고 Parent를 Body로 지정합니다. 이빨이 떨어진 파츠면 Jaw에 웨이트 1.0으로 고정.',
    '가슴지느러미 뿌리에서 좌우 각 1본. %s 복제 + %s 미러로 대칭을 맞춥니다.' % (kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 꼬리를 돌렸을 때 머리까지 끌려오면 Weight Paint에서 꼬리 본 경계를 다시 칠합니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 꼬리를 좌우 18°로 흔들고 턱을 5° 벌려 봅니다. FBX(Scale 0.01, Add Leaf Bones 해제)로 내보내기.',
    'Studio 3D Importer → AnimationController + Animator → Swim·Bite 클립.',
  ]),

# ── 10. 고래·돌고래형 ─────────────────────────────
'cetacean': dict(
  ai='불필요 — 고래류는 본 4개면 끝나는 단순 구조라 자동 리깅을 돌릴 이유가 없습니다. 10분 손작업이 더 빠릅니다.',
  short='Blender 본 {total}개',
  how='Root → Body → Tail1 → Tail2 4본(+ 등지느러미 1본). 꼬리 본 2개만으로도 고래 특유의 상하 유영이 나옵니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 몸통이 수평인지 확인합니다(고래류는 상하로 꼬리를 젓습니다).' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통 앞쪽에 Body, 뒤로 Tail1·Tail2를 %s로 연장합니다. 본은 몸통 중심선을 따라 일직선으로.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '가슴지느러미가 있으면 좌우 1본씩 추가하고, 등지느러미는 Body에 1.0으로 고정합니다.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 자동 웨이트 후 꼬리 끝이 뻣뻣하면 Weight Paint에서 Tail2를 진하게 칠합니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 꼬리를 위아래 12°씩 번갈아 흔들어 물결이 앞까지 이어지는지 확인.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim 클립.',
  ]),

# ── 11. 일반 어류 ─────────────────────────────────
'fish': dict(
  ai='불필요 — 본 3~5개짜리 단순 구조입니다. 자동 리깅은 오히려 시간이 더 걸립니다.',
  short='Blender 본 {total}개',
  how='Body → Tail1 → Tail2(또는 Tail3) + 가슴지느러미 좌우 + 턱(있으면) = {total}본. 가장 흔한 구성이라 한 번 익히면 나머지 물고기에 그대로 씁니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 머리 방향과 꼬리 위치를 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통 중앙에 Body, 꼬리로 %s를 눌러 Tail1·Tail2를 뽑습니다. 몸이 길면 한 본 더.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '턱이 벌어지는 모델은 Jaw 1본, 등지느러미는 Body에 고정, 가슴지느러미는 좌우 1본씩.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 물고기는 몸통 전체가 한 덩어리라 대부분 자동으로 잘 붙습니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 꼬리를 좌우 15~20°로 흔들고, 가슴지느러미를 살짝 벌려 봅니다.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim 클립.',
  ]),

# ── 12. 납작한 광어형 ─────────────────────────────
'flatfish': dict(
  ai='불필요 — 납작한 몸이라 본 5개로 끝납니다. 자동 리깅이 오히려 몸을 세워 버립니다.',
  short='Blender 본 {total}개',
  how='가로로 누운 척추 4본 + 꼬리 1본 = {total}본. 몸이 납작해서 본을 가로로 눕히고 위아래로 흔들면 파도처럼 물결칩니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 몸이 바닥에 눕힌 자세인지 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통을 가로로 가로지르며 %s로 Spine1~4를 뽑습니다. 본은 납작한 면 안쪽에.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '꼬리 1본을 끝에 붙이고, 눈 쪽이 위로 오게 축을 맞춥니다.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 본을 위아래로 8°씩 위상차를 두고 흔들면 지느러미가 물결치는 것처럼 보입니다.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim 클립.',
  ]),

# ── 13. 해마 ──────────────────────────────────────
'seahorse': dict(
  ai='불필요 — 본 3본이면 충분합니다. 해마는 몸이 세로로 서 있어서 본 방향만 주의하면 됩니다.',
  short='Blender 본 {total}개',
  how='몸통 1본 + 말린 꼬리 2본 + 등지느러미 1본 = {total}본. 몸이 세로로 서 있으니 본도 세로로 뽑습니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 해마가 세로로 서 있는지(머리가 위) 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 머리 아래에 Body, 아래로 %s를 두 번 눌러 꼬리를 따라가며 Tail1·Tail2. 꼬리가 말린 부분은 곡선을 따라 배치합니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '등지느러미 1본을 등에 붙입니다. 이 모델은 폴리곤이 10만을 넘으니 Decimate 0.4를 먼저 적용하세요.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 꼬리를 살짝 말고 등지느러미를 빠르게 떨어 봅니다(해마는 등지느러미로 나아갑니다).',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Idle·Swim 클립.',
  ]),

# ── 14. 게·집게 ───────────────────────────────────
'crab': dict(
  ai='비추천 — 다리 6~8개가 방사형이라 자동 리깅이 붙이지 못합니다. 다리마다 1본만 심으면 되니 손이 가장 적게 가는 모델입니다.',
  short='본 {total}개 또는 파츠 분리',
  how='몸통 1본 + 다리 6~8개(각 1본) + 집게 2본 = {total}본. 다리는 무릎에서 꺾이게 2본으로 나누면 더 자연스럽습니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 몸통과 다리 방향을 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통 중앙에 Body, 다리 하나의 뿌리에서 바깥으로 %s를 눌러 1~2본을 뽑고 다리마다 반복합니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '집게는 집게뿌리에 Claw_L·Claw_R 1본씩. 다리 이름은 Leg1~Leg8로 규칙을 맞춥니다.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 다리끼리 웨이트가 섞이면 Weight Paint에서 다리별로 정리합니다.' % (kb('Ctrl')+'+'+kb('P')),
    '더 간단한 대안: 다리를 %s → Selection으로 떼고 Studio에서 Motor6D로 몸통에 연결 → 코드로 다리마다 위상차를 주고 흔들기(가이드 B-2).' % kb('P'),
    'Pose Mode에서 다리를 차례로 들어 옆으로 걷는 동작을 확인. FBX(Scale 0.01)로 내보내기.',
    'Studio 3D Importer → AnimationController + Animator → Walk·Idle 클립.',
  ]),

# ── 15. 랍스터·새우·이소포드 ──────────────────────
'crustacean': dict(
  ai='비추천 — 마디가 많은 갑각류는 자동 리깅이 마디를 구분하지 못합니다. 다리 1본 + 배 1~2본이면 충분합니다.',
  short='Blender 본 {total}개',
  how='몸통 1본 + 다리 4본 + 집게 2본 + 배(꼬리) 1~2본 = {total}본. 배를 2본으로 나누면 말아 올리는 동작이 됩니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 몸통이 가로로 긴 방향을 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통에 Body, 배 마디를 따라 %s를 눌러 Tail1·Tail2를 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '다리 4쌍은 뿌리에서 1본씩, 집게 2본은 집게뿌리에. 다리는 짧아서 1본이면 충분합니다.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 마디가 뭉개지면 Weight Paint에서 마디 경계를 살짝 조입니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 배를 위로 말아 올리고 다리를 잰걸음처럼 흔들어 봅니다.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim·Idle 클립.',
  ]),

# ── 16. 해파리 ────────────────────────────────────
'jelly': dict(
  ai='불필요 — 우산은 스케일로, 촉수는 코드로 흔들면 됩니다. 본을 심어도 결과 차이가 거의 없습니다.',
  short='본 6~9개 또는 코드',
  how='우산 3본(또는 스케일 애니메이션) + 촉수 6본 = 9본. 우산은 Scale로 맥동시키고, 촉수는 본 회전을 살짝 늦게 따라오게 하면 해파리처럼 보입니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 우산이 위를 향하는지 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 우산 중앙에서 아래로 Bell1~3을 %s로 연장하고, 촉수 뿌리마다 1본씩 총 6본을 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights.' % (kb('Ctrl')+'+'+kb('P')),
    '우산 맥동은 본보다 <b>Scale 키프레임</b>이 자연스럽습니다. Animation Editor에서 Bell1의 Scale을 0.9↔1.1로 왕복시키세요.',
    '촉수는 Bell 아래 본을 10°씩 위상차를 두고 흔들면 물결이 따라 내려옵니다.',
    '본을 안 심는 대안: 모델 전체를 %s로 0.95↔1.05 왕복 Tween + 촉수는 코드로 살짝 기울이기(가이드 C).' % kb('Scale'),
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Pulse 클립.',
  ]),

# ── 17. 거북 ──────────────────────────────────────
'turtle': dict(
  ai='비추천 — 등껍데기와 지느러미 구조가 인간형과 달라 자동 리깅이 지느러미를 놓칩니다. 지느러미 4본만 직접 심으면 됩니다.',
  short='Blender 본 {total}개',
  how='척추 2본 + 목 2본 + 앞지느러미 각 2본 + 뒷지느러미 각 1본 = {total}본. 등껍데기는 척추 본에 웨이트 1.0으로 고정해 통째로 움직입니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 이 모델은 폴리곤이 10만을 넘으니 Decimate 0.4를 먼저 적용하세요.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통에 Spine1·Spine2, 목으로 2본(%s로 연장).' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E')),
    '앞지느러미 뿌리에서 2본씩, 뒷지느러미 뿌리에서 1본씩. 이름은 Flipper_FL·FR·BL·BR.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 그리고 등껍데기 정점을 선택해 Spine1 웨이트를 1.0으로 고정합니다(껍데기가 휘면 안 됨).' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 앞지느러미를 크게(30°), 뒤를 작게(15°) 저어 봅니다.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim 클립.',
  ]),

# ── 18. 물개·바다코끼리 ───────────────────────────
'seal': dict(
  ai='불필요 — 척추 2본 + 지느러미 4본이면 끝입니다. 자동 리깅을 돌릴 이유가 없습니다.',
  short='Blender 본 {total}개',
  how='척추 2본 + 앞·뒤 지느러미 4본 = {total}본. 물개는 앞지느러미를 크게 젓고 몸통은 살짝만 굽힙니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 몸통이 수평인지 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통을 따라 Spine1·Spine2 두 본만 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab')),
    '앞지느러미 좌우 1본씩, 뒷지느러미 좌우 1본씩. %s 복제 + %s 미러로 대칭.' % (kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 앞지느러미를 35° 위아래로 젓고 몸통을 5°만 굽혀 봅니다.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim 클립.',
  ]),

# ── 19. 클리오네(날개) ────────────────────────────
'pteropod': dict(
  ai='불필요 — 날개 2쌍이면 끝나는 단순 구조입니다. 날개를 파츠로 떼면 더 쉽습니다.',
  short='본 5개 또는 파츠 분리',
  how='날개 좌우 2본씩 + 꼬리 1본 = 5본, 또는 날개를 파츠로 떼어 Motor6D로 나비처럼 젓기. 물개처럼 위아래로 젓는 동작이면 충분합니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms.' % (kb('Ctrl')+'+'+kb('A')),
    '%s → %s → %s → 몸통에 Root, 날개 뿌리에서 바깥으로 2본씩 좌우로 뽑습니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab')+'+'+kb('E')),
    '꼬리 1본을 아래로 붙입니다. 날개는 얇아서 자동 웨이트가 잘 먹습니다.',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 날개를 위아래 30°로 젓습니다. 더 간단히 하려면 날개를 %s → Selection으로 떼고 Motor6D로 회전(가이드 B-2).' % kb('P'),
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Fly 클립.',
  ]),

# ── 20. 조개 ──────────────────────────────────────
'shell': dict(
  ai='해당 없음 — 본을 심을 필요가 없습니다. 껍데기 위/아래를 나눠 경첩만 만들면 됩니다.',
  short='경첩 Motor6D 1개',
  how='본 대신 껍데기를 위/아래 파츠로 나누고 Motor6D 1개로 경첩을 만듭니다. 열고 닫는 동작만 있으면 되니 10분이면 끝납니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 위/아래 껍데기가 이미 분리돼 있으면 그대로 씁니다.' % (kb('Ctrl')+'+'+kb('A')),
    '한 덩어리면 Edit Mode에서 위쪽 껍데기 면을 선택 → %s → Selection으로 분리합니다. 경첩(힌지) 위치가 회전축입니다.' % kb('P'),
    '분리한 파츠의 원점을 경첩에 맞춥니다. 3D 커서를 경첩에 놓고 %s → Origin to 3D Cursor.' % (kb('Object')+' → '+kb('Set Origin')),
    'FBX로 각각 내보내고 Studio에서 Model로 묶습니다. Motor6D의 Part0=아래껍데기, Part1=위껍데기, 둘 다 Anchored 해제·CanCollide 해제.',
    'C0에 경첩 위치를, C1은 각도만 바꿔 열고 닫습니다(가이드 B-2 코드의 motor.Transform 방식).',
    'Animation Editor로 0°↔-25° 클립을 만들거나 Tween으로 무한 반복시킵니다(가이드 C의 Tween 예시).',
  ]),

# ── 21. 감긴 뱀(요르문간드) ──────────────────────
'jormungandr': dict(
  ai='비추천 — 두 바퀴로 감긴 몸통은 자동 리깅이 척추 축을 잡지 못해 본이 엉킵니다. 감긴 곡선을 따라 직접 심어야 합니다.',
  short='Blender 본 {total}개',
  how='감긴 몸통 Spine 8본 + 목 3본 + 턱 1본 + 팔 2×3본 + 등지느러미 4본 + 꼬리 2본 = {total}본. 35파츠 중 몸통 주 파츠가 90%라, 몸통을 따라 본을 심고 나머지는 본에 고정하거나 파츠로 분리합니다.',
  steps=[
    'glTF 임포트 → %s → All Transforms. 감긴 몸통이 어느 평면에서 도는지 옆·위에서 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    '몸통 주 파츠(11,447 tris)를 기준으로 작업합니다. 등지느러미 4조각과 발톱처럼 떨어진 파츠는 나중에 흔들 수 있게 그대로 두고, 몸통만 합칩니다.',
    '%s → %s → %s → 꼬리 끝에 Root, 감긴 몸통을 따라 %s를 8번 눌러 Spine1~8을 뽑습니다. 본은 감긴 곡선 <b>안쪽</b>에, head는 앞 본 tail에 %s+클릭으로 붙입니다.' % (kb('Shift')+'+'+kb('A'), kb('Armature'), kb('Tab'), kb('E'), kb('Ctrl')),
    '목으로 3본(Neck1~3)을 세우고, 턱 관절에 Jaw 1본을 따로 뽑아 Parent를 Neck3로 지정합니다. 턱이 별도 파츠면 Jaw에 웨이트 1.0.',
    '팔 2개는 어깨에서 %s를 두 번(Upper·Lower·Hand), %s 복제 + %s 미러로 반대쪽. 발톱 파츠는 Hand 본에 1.0으로 고정합니다.' % (kb('E'), kb('Shift')+'+'+kb('D'), kb('Ctrl')+'+'+kb('M')),
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. <b>감긴 몸통은 본끼리 가까워 옆 바퀴 정점까지 칠해지기 쉽습니다</b> — Weight Paint에서 다른 바퀴가 칠해지면 0으로 지웁니다.' % (kb('Ctrl')+'+'+kb('P')),
    'Pose Mode에서 본을 10°씩 차례로 돌려 감긴 몸이 풀리는 동작을 확인합니다. 이게 이 모델의 핵심 동작입니다.',
    'FBX(Scale 0.01, Add Leaf Bones 해제, Limit to Selected) → Studio 3D Importer → AnimationController + Animator → Coil(감긴 자세)·Strike(풀며 덮치기) 클립.',
  ]),

# ── 22. 고블린 상어 ──────────────────────────────
'goblinshark': dict(
  ai='불필요 — 본 2~6개로 끝나는 단순 구조입니다. 게다가 아래턱이 이미 별도 파츠라 본 없이 턱만 떼어 움직이는 쪽이 더 빠릅니다.',
  short='본 6개 또는 턱 파츠 분리',
  how='아래턱·아가미가 별도 조각(1,138 tris)이라 턱만 %s → Selection으로 떼어 Motor6D로 여닫으면 본이 필요 없습니다. 본을 심는다면 Tail 2 + Jaw 1 + 가슴지느러미 2 + 눈 2 = {total}본.' % kb('P'),
  steps=[
    'glTF 임포트 → %s → All Transforms. 길쭉한 주둥이와 아래로 처진 턱의 위치를 확인합니다.' % (kb('Ctrl')+'+'+kb('A')),
    'Edit Mode(%s)에서 아래턱·아가미 파츠를 선택 → %s → Selection으로 분리합니다. 이빨 20여 조각은 턱에 %s로 합쳐 턱 파츠 하나로 만드세요.' % (kb('Tab'), kb('P'), kb('Ctrl')+'+'+kb('J')),
    '턱 파츠의 원점을 턱 관절로 옮깁니다. 3D 커서를 관절에 놓고 %s → Origin to 3D Cursor.' % (kb('Object')+' → '+kb('Set Origin')),
    '본을 심는 경우: 몸통 가운데 Root → Tail1 → Tail2, 턱 관절에 Jaw 1본(Parent=Body), 가슴지느러미 좌우 1본. 눈 2본은 취향껏(깜빡임 안 할 거면 생략).',
    '메시 → Armature 순으로 선택 → %s → With Automatic Weights. 아래턱·이빨이 머리에 끌리면 Jaw 본에 1.0으로 고정합니다.' % (kb('Ctrl')+'+'+kb('P')),
    '본 없이 가는 쪽이 더 쉽습니다: 턱을 Studio에서 Motor6D(Part0=머리, Part1=턱)로 연결하고 코드로 여닫기(가이드 B-2). <code>motor.Transform = CFrame.Angles(math.rad(math.sin(t*2)*15), 0, 0)</code>.',
    'Pose Mode에서 턱을 25° 벌려 이빨이 겹치지 않는지 확인합니다. 고블린 상어는 턱이 앞으로 튀어나오는 동작이 포인트입니다.',
    'FBX(Scale 0.01) → Studio 3D Importer → AnimationController + Animator → Swim·Bite 클립.',
  ]),

# ── 23. 코드만 ────────────────────────────────────
'code': dict(
  ai='해당 없음 — 관절이 없는 실루엣이라 리깅이 필요 없습니다. Luau 코드만으로 충분합니다.',
  short='Luau만 · 리깅 없음',
  how='리깅 없이 Luau로 통통 튀기·기울이기·회전시키기. 모델 전체를 %s로 흔드는 것만으로 펫처럼 보입니다.' % kb('CFrame'),
  steps=[
    'glTF 또는 FBX를 Studio 3D Importer로 올리고 Model의 PrimaryPart를 몸통으로 지정합니다.',
    'Model 안에 Script를 만들고 아래 코드를 붙여 넣습니다(카드 상세의 Luau 예시).',
    'Anchored는 <b>해제</b>, CanCollide는 <b>해제</b>. 펫이 바닥을 뚫고 떨어지면 BodyPosition이나 Weld로 고정합니다.',
    'math.sin의 속도(2 → 3)와 진폭(0.25 → 0.4)을 바꿔 모델 크기에 맞춥니다. 작은 모델일수록 진폭을 줄이세요.',
    '몸이 꺾이는 움직임이 필요해지면 그때 B-1로 넘어가 본 2개만 심으면 됩니다.',
  ]),
}

# 기본 how/steps가 모델별로 달라야 하는 부분 보정
RIG['eel']['how'] = 'Root에서 몸통을 따라 6~8본 + 꼬리 2본 + 턱 1본(있으면) = {total}본. 긴 몸통은 2~4스터드마다 본 1개가 적당합니다.'

sum_tris = 0
out = []
for m in models:
    name = m['name']
    rc = RECIPE_OF.get(name, 'code')
    m['rc'] = rc
    total = TOTAL.get(name)
    if rc == 'code':
        m['rc'] = 'code'
        total = 0
    m['total'] = total
    m['m'] = RIG[rc]['short'].replace('{total}', str(total or ''))
    m['f'] = m['file']
    m['k'] = ' '.join([m['name'], m['en'], m['file'].lower(), (m['bones'] or '')]).lower()
    sum_tris += int(m['tris'])
    out.append({
        'n': m['name'], 'e': m['en'], 'c': m['cat'], 'i': m['img'],
        't': m['tris'], 'p': m['parts'], 'd': m['dim'], 'r': m['reason'],
        'b': m.get('bones'), 'code': m.get('code'), 'rc': rc, 'm': m['m'],
        'f': m['f'], 'k': m['k'], 'total': total,
    })

print('models', len(out), 'tris', sum_tris)
missing = [m['name'] for m in models if m['name'] not in RECIPE_OF]
print('recipe missing:', missing)

rig_json = {k: {'ai': v['ai'], 'how': v['how'], 'steps': v['steps']} for k, v in RIG.items()}
# 단계 안의 {join} 토큰 처리
for k, v in rig_json.items():
    v['steps'] = [s.replace('{join}', JOIN_STEP) if '{join}' in s else s for s in v['steps']]

tpl = open('tools/template.html', encoding='utf-8').read()
tpl = tpl.replace("/*__DATA__*/[]", json.dumps(out, ensure_ascii=False, separators=(',', ':')))
tpl = tpl.replace("/*__RIG__*/{}", json.dumps(rig_json, ensure_ascii=False, separators=(',', ':')))
tpl = tpl.replace('3,636,069', format(sum_tris, ','))
counts = {1: 0, 2: 0, 3: 0}
for x in out:
    counts[x['c']] += 1
tokens = {'TOTAL': len(out), 'N1': counts[1], 'N2': counts[2], 'N3': counts[3],
          'SRC': len(out) + 14, 'DUP': 14, 'TRIS': format(sum_tris, ',')}
for k, v in tokens.items():
    tpl = tpl.replace('{{%s}}' % k, str(v))
print('counts', counts)
open('index.html', 'w', encoding='utf-8').write(tpl)
print('written', len(tpl), 'bytes')
