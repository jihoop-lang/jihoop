# jihoop 문서

[신호등 예제로 시작해 보세요](start.md). 프로그램을 작성하고 신호가
바뀌는 순서를 고친 뒤, 세 번 바꾸면 처음 색으로 돌아온다는 주장을
컴파일러로 확인합니다. 웹에서는 브라우저에서 직접 실행할 수 있고
[jihoop을 설치](https://jihoop-lang.github.io/jihoop/#install)하면
터미널에서도 따라 할 수 있습니다.

`jihoop doc`은 목차를 보여 주고 `jihoop doc start`는 첫 수업을 엽니다.
`jihoop search 검색어`로 [문서를 검색](compiler.md#터미널에서-문서-읽기)할 수 있습니다.
기본 설치 위치에서 다음과 같이 한국어 문서 경로를 지정하세요.

```sh
export JIHOOP_DOCS="$(dirname "$(readlink -f "$(command -v jihoop)")")/../docs/ko"
jihoop doc start
jihoop search 요네다
```

`unset JIHOOP_DOCS`로 기본 영문 문서로 돌아갑니다. 예제는 설치한
`@std`, `@libmath`, `@libjihoop` 라이브러리를 사용합니다. `./dev`나 `out/jihoop`으로
시작하는 명령은 저장소를 내려받은 디렉터리에서 실행하세요.

## 첫걸음

- [첫 프로그램과 증명](start.md)에서 신호등이 어느 색에서 출발하든 규칙을 지키는지 검사합니다.
- [언어 가이드](language.md)에서 문법, 값, 포인터, 패턴, 컴파일 타임 실행과 특수화를 익힙니다.
- [Jihoop Script](script.md)로 동적 타입의 `.jhps` 프로그램을 실행하고 Jihoop 함수를 호출해 단독 실행 파일을 만듭니다.
- [모듈과 공개 범위](modules.md)에서 묶음 가져오기, 이름 공간, 지역 `open`, 매개변수화된 모듈과 비공개 구현 파일을 다룹니다.
- [프로젝트와 패키지](packages.md)에서 `jihoop.jihoop`, 로컬 및 Git 의존성,
  `@std`, 잠금 파일과 오프라인 빌드를 다룹니다.

## 타입과 증명

- [큐비컬 프로그램과 증명](cubical.md)에서 의존 타입,
  [우주 매개변수](cubical.md#우주-매개변수), 경로, 동치, 계산 가능한 유니밸런스와
  네이티브 코드의 관계를 살펴봅니다.
- [증명 전술](tactics.md)에서는 `by` 블록, 하위 목표, 유한한 경우 분석, 귀납법과
  경로를 따른 다시 쓰기를 설명합니다.
- [고차 귀납 타입](hit.md)에서는 셀, 귀납법, 감김수와 토러스가 두 원의 곱과
  동치라는 증명을 다룹니다.
- [상호 귀납과 인덱스가 있는 타입족](families.md)에서는 동시 귀납법, 길이를
  추적하는 벡터, 이중 덮개와 인덱스가 있는 동일성 타입을 살펴봅니다.
- [중첩 재귀](nested.md)에서는 사용자가 정의한 컨테이너에 자식을 담는 트리를 접고
  귀납법을 적용합니다.
- [귀납적 귀납 타입](inductive.md)에서는 문맥, 타입이 붙은 항과 서로에게 의존하는
  타입족의 해석을 다룹니다.
- [집합 절단과 몫](quotients.md)에서는 평행한 경로를 동일시하고, 연산을 동치류
  위에 정의하고, ℤ/2ℤ와 𝔽₂의 덧셈군이 동형임을 보입니다.

## 수학

- [수학 라이브러리](math.md)에서 `@libmath/`의 모듈을 주제별로 찾고 증명을 검사합니다.
- [초한기수](cardinal.md)에서는 자연수 순서쌍에 번호를 매기고 목록에서 빠지는
  수열을 만든 뒤 알레프와 베트 계열을 반복 극한까지 비교합니다.
- [군, 환, 체](algebra.md)에서는 군의 유니밸런스, 원과 토러스와 구의 기본군,
  원소가 두 개인 체를 다룹니다.
- [8자 공간](eight.md)에서는 기본군이 자유군임을 보이고 루프의 동등성을 판정하며
  토러스로 가는 사상을 계산합니다.
- [범주와 요네다 보조정리](yoneda.md)에서는 항등사상에서의 값으로 자연변환을
  복원하고 요네다 매장이 충실충만함을 증명합니다.
- [모나드와 클라이슬리 합성](monad.md)에서는 `bind`의 법칙을 이끌어 내고 임의의
  모노이드로 Writer 모나드를 만듭니다.
- [대수기하학과 스킴](geometry.md)에서는 자리스키 스펙트럼, 국소환, 구조층, 아핀
  차트와 사상을 구성합니다.
- [아핀 좌표 복원하기](affine.md)에서는 기본 열린집합의 함수를 복원하고
  방정식으로 닫힌 부분스킴을 정의합니다.
- [열린 몰입을 따라 스킴 붙이기](gluing.md)에서는 두 차트로 스킴을 구성하고
  사상과 전역 함수환을 구합니다.
- [미분과 접공간](differential.md)에서는 교차하는 두 직선의 접벡터를 구하고
  다항식, 이원수, 켈러 미분과 몫환의 관계를 살펴봅니다.
- [드람 코호몰로지와 호지 필트레이션](derham.md)에서는 닫힌 형식과 완전형식을
  구분하고 외적, 코호몰로지의 곱과 처음 두 페이지를 계산합니다.
- [사영직선과 체흐 코호몰로지](projective.md)에서는 아핀 차트 두 개에서
  사영직선의 호지 표를 계산하고 유수로 2차 동치류를 구합니다.
- [선다발과 전역 단면](bundles.md)에서는 두 국소 기저에서 선다발을 구성하고
  각 꼬임의 전역 단면을 구합니다.
- [사영직선의 꼬임과 유수 쌍대성](twists.md)에서는 두 차트에서 모든 꼬임의
  체흐 코호몰로지를 계산하고 유수로 완전 쌍대성을 증명합니다.
- [유도 대수기하학](derived.md)에서는 호모토피 가군, 단체 구조층과 분해를 이용한
  텐서곱을 구성하고 제곱 영 확장과 유도 자기교차를 살펴봅니다.

## 컴파일러와 도구

- [라이브러리 레퍼런스](api.md)에서 모듈의 의존성, 선언과 소스 위치를 찾습니다.
- [컴파일러와 명령줄](compiler.md)에서는 드라이버, 중간 명령어와 tinyasm 백엔드를 설명합니다.
- [타깃과 교차 컴파일](targets.md)에서는 리눅스와 WASI, 호스트 간 테스트를 다룹니다.
- [최적화](optimization.md)에서는 공통 최적화, 타깃별 코드 생성과 코드 크기를 살펴봅니다.
- [GCC와 성능 비교](benchmarks.md)에서 측정값과 재현 방법을 확인할 수 있습니다.
- [부트스트랩과 테스트](bootstrap.md)에서는 Jihoo에서 출발하는 독립 경로를 포함해
  네이티브 컴파일러를 다시 빌드하고 검증합니다.
- [릴리스 노트](releases.md)에서는 0.4.0 이후의 변경 사항을 정리합니다.

## 읽어 볼 프로그램

| 소스 | 살펴볼 내용 |
| --- | --- |
| [hello.jhp](../../examples/hello.jhp) | 명령줄 인자와 바이트 문자열 |
| [modules](../../examples/modules/main.jhp) | 단위가 다른 두 모듈의 `bytes` 함수 함께 쓰기 |
| [groups](../../examples/modules/groups.jhp) | 정수와 비트에 같은 매개변수화된 모듈 적용하기 |
| [packages](../../examples/packages/jihoop.jihoop) | 로컬 라이브러리와 `@std`를 사용하는 앱 |
| [tree.jhp](../../examples/tree.jhp) | 스택에 직접 저장하는 재귀 합 타입 |
| [choice.jhp](../../examples/choice.jhp) | 컴파일 타임과 런타임에 같은 함수 실행 |
| [fibonacci.jhp](../../examples/fibonacci.jhp) | 상수 초기화 식에서의 재귀 |
| [option.jhp](../../examples/option.jhp) | 타입이 있는 파이프라인과 컴파일 타임 콜백 |
| [result.jhp](../../examples/result.jhp) | 결과 타입이 다른 함수들을 오류와 함께 연결하기 |
| [univalence.jhp](../../examples/univalence.jhp) | 런타임 표현이 다른 두 타입 사이의 운반 |
| [tactics.jhp](../../examples/tactics.jhp) | 신호등의 색이 세 번 뒤에 되돌아온다는 증명 |
| [circle.jhp](../../examples/circle.jhp) | 한 바퀴마다 두 값을 맞바꾸는 이중 덮개 |
| [winding.jhp](../../examples/winding.jhp) | 원 위의 네 루프에 대한 부호 있는 감김수 |
| [torus.jhp](../../examples/torus.jhp) | 군의 경로에서 얻는 두 감김수 |
| [eight.jhp](../../examples/eight.jhp) | 경로에서 계산한 소거표로 단어 약분하기 |
| [grove.jhp](../../examples/grove.jhp) | 크기 인덱스가 있는 나무와 숲 |
| [sheets.jhp](../../examples/sheets.jhp) | 인덱스가 있는 이중 덮개에서의 운반 |
| [orientation.jhp](../../examples/orientation.jhp) | 군의 루프를 따라 감김수의 부호 바꾸기 |
| [f2.jhp](../../examples/f2.jhp) | 증명된 체의 덧셈과 곱셈 |
| [scheme.jhp](../../examples/scheme.jhp) | Spec(𝔽₂ × 𝔽₂)의 두 차트에서 함수 붙이기 |
| [node.jhp](../../examples/node.jhp) | 두 직선이 만나는 점과 각 축에서 접벡터 구하기 |
| [differential.jhp](../../examples/differential.jhp) | 이원수 환에서 사라지지 않는 1차 코호몰로지의 생성원 |
| [plane.jhp](../../examples/plane.jhp) | 두 제곱 영 변수로 만든 2차 형식의 동치류 |
| [projective.jhp](../../examples/projective.jhp) | 사영직선의 두 좌표에서 유수로 2차 동치류 읽기 |
| [shift.jhp](../../examples/shift.jhp) | 두 멱등원이 제곱 영 확장의 π₁에 작용하는 방식 |
| [cardinal.jhp](../../examples/cardinal.jhp) | 대각선의 비트를 뒤집어 표에 없는 행 만들기 |
| [derived.jhp](../../examples/derived.jhp) | 유도 자기교차의 미분과 호모토피류 |
| [yoneda.jhp](../../examples/yoneda.jhp) | 모든 배선에서 두 전등의 상태 복원하기 |
| [monad.jhp](../../examples/monad.jhp) | Writer 모나드로 전등 명령을 순서대로 합치기 |
| [rose.jhp](../../examples/rose.jhp) | 각 노드에서 자식 트리의 리스트 접기 |
| [context.jhp](../../examples/context.jhp) | 입력에 따라 결과 타입이 달라지는 함수 해석하기 |
| [compiler/main.jhp](../../compiler/main.jhp) | 완전한 자체 호스팅 프로그램 |
