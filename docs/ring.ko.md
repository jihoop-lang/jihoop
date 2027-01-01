# Jihoop에서 검사하는 환 증명

[English](ring.md) · [네이티브 예제](../examples/ring.jhl) · [예제 풀이 모듈](../examples/ring_solver.jhl)

`ring C` 전술은 모듈을 사용해 다항식 등식을 증명으로 바꿉니다. 모듈이
가환환 `C`의 연산과 수식의 표현 방법, 수식을 계산하는 함수에 대한
정리를 제공합니다. 최종 증명은 이 정리를 호출하는 일반적인 항입니다.

## 작은 풀이 모듈 사용하기

저장소 루트에서 [예제](../examples/ring.jhl)를 실행하세요.

```sh
out/jihoop prove examples/ring.jhl
out/jihoop run examples/ring.jhl
```

원소가 두 개인 체에서 계산한 결과로 `1 = 1`이 출력됩니다. 같은 파일에는
임의의 `CommRing(A)`에 대한 증명도 있습니다. 직접 확인하려면 다음 내용을
저장소 루트의 `demo.jhl`에 저장하고 `out/jihoop check demo.jhl`을 실행하세요.

```jhl
import "examples/ring_solver.jhl" { exchange as ringSolver }
import "lib/math/ring.jhl" { CommRing, plus, times }

theorem exchange[A: Type](C: CommRing(A), x: A, y: A):
    Path(A, plus(fst(C), x, y), plus(fst(C), y, x)) by {
    ring C
}

theorem scaled[A: Type](C: CommRing(A), a: A, b: A, x: A, y: A, p: Path(A, x, y)):
    Path(A, times(fst(C), a, x), times(fst(C), a, y)) by {
    ring C using [(a, p)]
}
```

예제 모듈은 가장 바깥 덧셈이나 곱셈의 두 인자를 교환하거나, 등식들에
각각 계수를 곱해 더하는 증명을 처리합니다. `scaled`에서 `[(a, p)]`를
`[(b, p)]`로 바꿔 보세요. 지정한 계수로는 목표의 두 곱을 만들 수 없어
검사기가 `refl endpoints differ`를 보고합니다.

## 모듈 선택과 가정 전달

- `ring C`는 현재 범위에서 `ringSolver`라는 이름의 모듈을 찾습니다.
- `ring C via API.solver`는 공개된 모듈을 지정합니다. 같은 이름의 지역
  변수가 있으면 첫 번째 이름인 `API`를 가립니다.
- `ring C using [p]`는 `p`의 계수를 1로 둡니다. `(k, p)`처럼 쌍을 쓰면
  직접 계수를 지정할 수 있습니다. 각 가정은 목표와 같은 타입의 두 값을
  잇는 경로여야 합니다. 경로의 순서와 방향은 그대로 유지됩니다.

예를 들어 `p`가 `x = y`를, `q`가 `y = z`를 증명한다고 합시다. 예제의
`linear`는 `ring C using [(a, p), (b, q)]`로
`a·x + b·y = a·y + b·z`를 증명합니다.

[libmath의 `lambda` 브랜치](https://github.com/jihoop-lang/libmath/tree/lambda)는
가환환 다항식을 정규화하는 풀이 모듈을 제공합니다. 이 브랜치를
`../libmath`에 내려받았다면 다음 명령으로 증명을 직접 검사할 수 있습니다.

```sh
out/jihoop prove ../libmath/tests/ring_tactic.jhl
```

기존 프로젝트에는 `out/jihoop port`를 사용할 수 있습니다. 지원하는
`.jhp`의 순수 함수형 부분과 그 의존성을 변환합니다. 아직 존재하지 않는
출력 경로를 지정하세요. 변환기는 기본 연산과 충돌하는 이름을 바꾸며
임의의 부수 효과가 있는 프로그램까지 변환하지는 못합니다. 다음 명령은
네이티브 증명과 함께 배포되는 기존 소스에 적용한 예입니다.

```sh
out/jihoop port --package libmath ../libmath -o out/ring-demo ../libmath/tests/ring_tactic.jhp
out/jihoop prove out/ring-demo/libmath/tests/ring_tactic.jhl
```

## 검사기가 확인하는 내용

풀이 모듈은 매개변수가 없는 일반 모듈이어야 합니다. 모듈이 공개하는
이름과 각 역할은 아래와 같습니다. 네이티브 파일에서는 `out/jihoop port`가 기본
연산과의 충돌을 피하기 위해 만든 `empty_`와 `join_`도 쓸 수 있습니다.

| 공개 이름 | 역할 |
| --- | --- |
| `zero`, `one`, `neg`, `add`, `mul` | `C`에 적용한 연산의 타입을 검사하고 새 변수에 적용해 연산의 모양을 확인합니다. |
| `zeroTerm`, `oneTerm`, `negTerm`, `addTerm`, `mulTerm` | 각 연산에 대응하는 수식을 만듭니다. |
| `first`, `next`, `atom` | 나머지 항에 인덱스를 붙입니다. 목표와 가정에 같은 항이 나오면 같은 인덱스를 씁니다. |
| `empty`, `push` | 인덱스에 해당하는 값을 돌려주는 함수를 구성합니다. |
| `prove` | `C`, 값 조회 함수, 수식 두 개와 증명서를 받습니다. |
| `weight`, `join`, `proveUsing` | 계수를 붙인 가정들을 합칩니다. `proveUsing`은 증명서 앞에 이 조합과 순서대로 짝지은 원본 증명을 받습니다. |

검사기는 `refl`이 선택한 정리에서 요구하는 증명서의 타입에 맞는지,
차원 변수를 열어 둔 상태에서 증명이 성립하는지, 두 끝점이 모두 목표에
맞는지 검사합니다. `Path(A, x, x)`만 반환하는 모듈은 임의의 `y`에 대해
`Path(A, x, y)`를 증명할 수 없습니다.

탐색 한도는 서로 다른 항 64개, 가정 64개, 변환한 수식의 노드 합계
4,096개, 수식당 깊이 96입니다. 계산량과 생성한 항의 크기에도 한도가
있습니다. `x, f(x), f(f(x)), …`처럼 함수를 반복 적용한 경우에는 인덱스의
생성자와 두 가지 조회 규칙을 검사한 뒤 귀납법으로 조회 함수를 짧게
표현할 수 있습니다. 한도를 넘는 명제는 작은 보조정리로 나눠 보세요.
