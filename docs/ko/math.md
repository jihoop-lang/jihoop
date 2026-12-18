# 수학 라이브러리

[표준 라이브러리](packages.md#표준-라이브러리)의 `@std/math/` 아래에 수학 모듈이
있습니다. 설치하면 단일 파일과 프로젝트 모두 오프라인에서 쓸 수 있습니다. 브라우저
플레이그라운드에서 `main` 함수가 있는 프로그램을 실행할 때도 같은 경로를
사용합니다.

이 증명을 `odd.jhp`로 저장하고 `jihoop check odd.jhp`를 실행해 보세요. 홀짝성을
다루는 모듈에 부호 있는 정수와 2로 나눈 나머지 연산이 들어 있습니다.

```jihoop check
include "@std/math/algebra/parity.jhp"

theorem minusOneIsOdd : Path(Bool, oddInt(Below(zero)), true) { refl }
```

## 모듈 찾기

첫 증명은 [불 값의 부정](tactics.md)부터 시작하세요. 군에 익숙하면
[감김수](hit.md#감김수)에서 [기본군](algebra.md)으로 이어 가세요. 기하학이
궁금하다면 [멱영원이 있는 점](geometry.md#0이-아닌-멱영원이-있는-점)과 그
[유도 자기교차](derived.md#유도-자기교차)를 비교해 보세요.

| 주제 | 불러올 경로의 예 | 더 읽을 내용 |
| --- | --- | --- |
| [기초](../../lib/math/foundations/) | `@std/math/foundations/cubical.jhp` | [경로와 유니밸런스](cubical.md), [몫](quotients.md) |
| [자료형](../../lib/math/data/) | `@std/math/data/integer.jhp` | [벡터](families.md), [리스트](nested.md), [타입이 있는 구문](inductive.md) |
| [기수](../../lib/math/cardinal/) | `@std/math/cardinal.jhp` | [가산성, 알레프, 베트와 극한](cardinal.md) |
| [대수학](../../lib/math/algebra/) | `@std/math/algebra/group.jhp` | [군, 환, 체](algebra.md), [몫군](quotients.md) |
| [대수기하학](../../lib/math/geometry/) | `@std/math/geometry.jhp` | [아이디얼, 스펙트럼과 스킴](geometry.md) |
| [유도 대수기하학](../../lib/math/derived/) | `@std/math/derived/core.jhp` | [유도 아핀, 호모토피와 예제](derived.md) |
| [위상수학](../../lib/math/topology/) | `@std/math/topology/winding.jhp` | [원과 토러스](hit.md), [8자 공간](eight.md) |
| [범주론](../../lib/math/category/) | `@std/math/category/yoneda.jhp` | [전층](yoneda.md), [모나드](monad.md) |

군, 환, 체와 몫 라이브러리를 함께 쓰려면 `@std/math/algebra.jhp`를 불러오세요.
`@std/math/commutative.jhp`에는 환 준동형, 가군, 분할 제곱 영 확장, 아이디얼,
몫환과 국소화가 들어 있습니다. `@std/math/geometry.jhp`에서도 이 모듈을
불러옵니다. 기본군과 그 계산에는 `@std/math/topology.jhp`를 쓰세요.
`@std/math/hit.jhp`, `@std/math/families.jhp`, `@std/math/inductive.jhp`는 예제를
귀납적 정의의 종류별로 묶습니다.

불러오는 파일은 모두 하나의 이름 공간을 공유합니다. 필요한 모듈만 지정하면 이름과
검사할 증명의 수를 줄일 수 있습니다. 위 증명에는 원에 대한 지식이 필요하지
않습니다. 반면 루프 감김수의 홀짝성을 계산하려면 두 주제를 결합한 모듈을 쓰세요.

```jihoop check
include "@std/math/topology/loopparity.jhp"

theorem oneTurnIsOdd : Path(Bool, fst(loopParity)(loop), true) { refl }
```

[전체 작업량 한도](compiler.md#큐비컬-작업량-한도)는 불러온 모듈에도 적용됩니다.
`@std/math/geometry.jhp`, `@std/math/derived/core.jhp`,
`@std/math/derived/spec.jhp`, `@std/math/derived.jhp`는 각각 단독으로 기본 한도
안에서 검사할 수 있습니다. 마지막 파일에는 유도 자기교차의 전체 구성이 들어
있습니다. 개별 구성은
[유도 대수기하학 모듈 선택](derived.md#불러올-모듈-선택하기)을 참고하세요.
`proof.jhp`에 `geometry.jhp`와 `derived.jhp`가 모두 필요하면
`jihoop check --cubical-total 32000000 proof.jhp`로 이번 실행의 한도를 높일 수
있습니다.

## 기존 구성 활용하기

개념을 정의하는 모듈을 선택하세요. 예를 들어 자연수에 관한 증명에는
[nat.jhp](../../lib/math/data/nat.jhp)를 불러오면 됩니다.
[natset.jhp](../../lib/math/data/natset.jhp)는 같은 두 수를 잇는 두 경로가
일치한다는 증명을 추가합니다. [integer.jhp](../../lib/math/data/integer.jhp)와
[intset.jhp](../../lib/math/data/intset.jhp)도 같은 방식으로 나뉩니다.

| 필요한 것 | 시작할 모듈 | 활용 예 |
| --- | --- | --- |
| `One`과 `star` | [foundations/unit](../../lib/math/foundations/unit.jhp) | 빈 환경과 전체 열린집합 |
| `IsProp`, `IsSet`과 부분 타입 | [foundations/sets](../../lib/math/foundations/sets.jhp) | 구조, 단면과 사상 집합 |
| 집합의 곱 | [foundations/product](../../lib/math/foundations/product.jhp) | Writer와 군의 직접곱 |
| 이항 연산과 그 보존 | [algebra/operation](../../lib/math/algebra/operation.jhp) | 군과 환의 준동형 |
| 결합 법칙과 항등원 법칙 | [algebra/monoid](../../lib/math/algebra/monoid.jhp) | Writer, 군과 환 |
| 군 준동형 | [algebra/grouphom](../../lib/math/algebra/grouphom.jhp) | 환 사상과 군 동형 |
| 가군과 선형 사상 | [algebra/module](../../lib/math/algebra/module.jhp) | 제곱 영 확장과 π₀의 πₙ 위 작용 |
| 선형 동형 | [algebra/moduleiso](../../lib/math/algebra/moduleiso.jhp) | 유도 아핀의 호모토피 가군에 주는 좌표 |
| 연산과 법칙으로 만든 가환환 | [algebra/commlaws](../../lib/math/algebra/commlaws.jhp) | 국소화와 단면환 |
| 구조를 보존하는 사상의 범주 | [category/structured](../../lib/math/category/structured.jhp) | 군과 환 |
| 환의 도표 | [category/ringcategory](../../lib/math/category/ringcategory.jhp) | 단체환과 단면의 제한 |

하나의 정의를 여러 [우주 수준](cubical.md#우주-매개변수)에서 쓸 수 있습니다. 예를
들어 단면환은 `Type1`에 있고 각 점의 싹은 `Type`에 있습니다. 환 준동형에 대한 일반
정리 `mapZero`를 둘 사이의 값매김에 바로 적용할 수 있습니다.

```jihoop check
include "@std/math/geometry/sectionring.jhp"

theorem evaluateZero(T: Space, O: RingSheaf(T), U: Open(T), x: Points(T), u: fst(U)(x))
    -> Path(fiber(T, fst(O), x), fst(sectionZero(T, O, U))(x, u), ringZero(fst(ringsAt(T, O, x)))) {
    mapZero[RingSections(T, O, U), fiber(T, fst(O), x)](
        sectionRing(T, O, U), ringsAt(T, O, x), sectionEvaluation(T, O, U, x, u))
}
```

## 기존 증명 갱신하기

- 같은 설치본의 컴파일러와 라이브러리를 쓰세요. 저장소에서는 `./dev`로 `.{u}`를
  이해하는 컴파일러를 빌드합니다.
- 직접 쓰는 모듈을 명시하세요. 예를 들어 벡터를 다루면서 `Int`를 쓰려면
  `data/integer.jhp`를, Writer에서 군의 곱을 쓰려면 `algebra/product.jhp`를,
  집합에서 유니밸런스 정리를 쓰려면 `foundations/univalence.jhp`를 추가합니다. 세
  경로는 모두 `@std/math/`로 시작합니다. `GroupIso`에는
  `@std/math/algebra/hom.jhp`가 필요합니다.
- `propLine`, `homUnit`, `homInverse` 등 일부 증명은 이제 불투명합니다. 경로의
  끝점은 여전히 계산됩니다. 가변 차원에서 본문을 펼치던 증명은 명시된 경로를
  사용하세요.
- `EnvUnit`, `startEnv`, `IsProp1`, `IsSet1`과 `CommRingLaws1`은 여전히
  동작합니다. 새 코드에는 `One`, `star`, `IsProp`, `IsSet`과 `CommRingLaws`를 쓸
  수 있습니다.
- 점별 증명으로 `Coordinates`를 만들었다면 `makeCoordinates`를 호출하세요. 저장된
  증명은 이제 단면 전체를 비교합니다. 줄기로 가는 사상에는 `evaluateAt`을 쓰세요.
- 중첩 쌍으로 `SimplicialRing`이나 `SimplicialHom`을 만들었다면 같은 점별 법칙을
  `makeSimplicialRing`과 `makeSimplicialHom`에 전달하세요. 법칙은 `actId`,
  `actCompose`, `simplicialNatural`로 읽습니다. 저장된 증명은 이제 환 준동형
  전체를 비교합니다.
