# 고차 귀납 타입

`hit` 선언으로 점, 점 사이의 경로, 경로 사이의 정사각형과 더 높은 차원의 셀을
도입할 수 있습니다. 이 생성자 위의 함수를 정의할 때는 큐비컬 코드에서 쓰던
`match`를 그대로 사용합니다. 검사기는 모든 면에서 각 경우의 결과가 일치하는지
확인합니다. 인덱스가 변하거나 여러 타입이 서로를 재귀적으로 쓰는 타입족은
[상호 귀납과 인덱스가 있는 타입족](families.md)을 참고하세요.

저장소에서 `./dev`로 빌드합니다. 다음 명령은 라이브러리를 검사하고 프로그램 두 개를 실행합니다.

```sh
out/jihoop check lib/libmath/hit.jhp
out/jihoop run examples/circle.jhp
out/jihoop run examples/winding.jhp
```

첫 프로그램은 원을 두 바퀴 돌면서 `true`, `false`, `true`를 출력합니다. 두 번째는
네 루프의 부호 있는 감김수를 계산합니다.

## 원 정의하기

각 예제를 `demo.jhp`로 따로 저장하고 `jihoop check demo.jhp`를 실행하세요.

```jihoop check
hit Circle {
    base: Circle
    loop: Path(Circle, base, base)
}

def reverse(x: Circle) -> Circle {
    match x { base => base, loop(i) => loop(~i) }
}

theorem reverseTwice(x: Circle) -> Path(Circle, reverse(reverse(x)), x) {
    match x { base => refl, loop(_) => refl }
}
```

`loop(i0)`과 `loop(i1)`은 모두 `base`로 줄어듭니다. 차원 `i`가 자유 변수일 때는 항
`loop(i)`에 방향이 남습니다. `reverseTwice`의 루프 분기에서는 차원 반전 두 번이
서로 상쇄됩니다.

의존 매칭에서는 기대 결과가 매칭 대상 변수를 참조할 수 있습니다. 검사기는 각
생성자에 맞게 결과를 특수화하고 본문을 검사합니다. 뒤에 오는 인자가 그 변수에
의존한다면 매칭 전에 그 인자들을 결과 함수 안으로 옮기세요. 의존 제거 원리는
[circleInd](../../lib/libmath/topology/circle.jhp)를 참고하세요.

## 감김수

한 방향으로 한 바퀴 돌면 $1$, 반대로 돌면 $-1$을 얻습니다. 경로를 이어 붙이면 이
값들이 더해집니다.

$$
\operatorname{wind}(p\cdot q)=\operatorname{wind}(p)+\operatorname{wind}(q).
$$

원 위의 타입족은 루프에 동치를 대응시킬 수 있습니다.
[이중 덮개](../../examples/circle.jhp)는 불 값의 부정을 씁니다.
[정수 덮개](../../lib/libmath/topology/winding.jhp)는 `ua`를 사용해
[부호 있는 정수](../../lib/libmath/data/integer.jhp) 위에서 다음 정수로 가는 동치를
대응시킵니다. 루프를 앞으로 따라가면 1을 더하고 뒤로 따라가면 1을 뺍니다.

```jihoop check
import "@libmath/data/integer.jhp" { Above, Below, Int }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/circle.jhp" { base, loop }
import "@libmath/topology/winding.jhp" { Loops, decodeEncode, loopSpace, turns, winding }

theorem one : Path(Int, transport(loopSpace, loop), Above(suc(zero))) { refl }
theorem minusOne : Path(Int, winding(sym(loop)), Below(zero)) { refl }
theorem home : Path(Int, winding(concat(loop, base, sym(loop))), Above(zero)) { refl }

theorem roundTrip(p: Loops) -> Path(Loops, turns(winding(p)), p) {
    decodeEncode(base, p)
}
```

`Above(n)`은 음이 아닌 정수 `n`을, `Below(n)`은 `-(n+1)`을 나타냅니다. 이들은
논리적 생성자이므로 기계 정수의 비트 폭이 없습니다.
[실행 예제](../../examples/winding.jhp)는 일반 `fn` 코드에 전달하기 전에 결과를
유한한 태그로 바꿉니다.

라이브러리는 `Loops`를 `Path(Circle, base, base)`로 두고 `Equiv(Loops, Int)`를
증명합니다. 두 사상과 그 법칙은
[Licata와 Shulman의 인코딩과 디코딩 논증](https://arxiv.org/abs/1301.3443)을
구현합니다.

1. `winding`은 정수 덮개에서 루프를 따라 0을 운반합니다.
2. `turns`는 귀납법으로 해당하는 루프의 거듭제곱을 만듭니다. `turnsStep`은 양의
   루프를 더하면 앞의 음의 한 걸음이 상쇄됨을 보입니다. 이를 통해 `turns`를 모든
   끝점에서의 디코더로 확장합니다.
3. `decodeEncode`는 경로를 그 끝점과 함께 수축합니다. `encodeDecode`는 정수에 대한
   귀납법으로 만든 회전 수를 셉니다.
4. `loopSpace`는 얻은 동치에 유니밸런스를 적용합니다. `windingConcat`은 임의의 두
   루프를 이으면 감김수가 더해짐을 증명합니다.

## 정사각형 전체 검사하기

토러스에는 점 하나, 루프 두 개와 정사각형 하나가 있습니다.
정사각형 `tile`의 가로 두 변은 `lon`이고 세로 두 변은 `lat`입니다.
네 꼭짓점은 모두 같은 점 `origin`입니다.

```diagram square tile
origin --lon--> origin --lat--> origin
origin --lat--> origin --lon--> origin
```

첫 번째 원으로 사영해 봅시다. 가로 두 변은 `loop`를 따라가고 세로 두 변은
`base`에 머무릅니다.

```jihoop check
import "@libmath/topology/circle.jhp" { Circle, base, loop }
import "@libmath/topology/torus.jhp" { Torus, lat, lon, origin, tile }

def first(t: Torus) -> Circle {
    match t {
        origin => base
        lon(i) => loop(i)
        lat(j) => base
        tile(i, j) => loop(i)
    }
}
```

[선언](../../lib/libmath/topology/torus.jhp)에서 `tile`의 타입은
`PathP(path i => Path(Torus, lon(i), lon(i)), lat, lat)`입니다. `i`를 어느 끝에
고정해도 `lat(j)`를 얻습니다. `j`를 고정하면 `lon(i)`를 얻습니다. 마지막 경우에
`loop(j)`를 반환해 보세요. 네 꼭짓점은 여전히 `base`로 가지만 열린 변에서 일치하지
않아 검사기가 이 사상을 거부합니다. `torusEquiv`는 두 원의 곱과 동치임을 증명하고
`torusPath`는 이 동치를 타입 사이의 경로로 바꿉니다.

[2차원 구면](../../lib/libmath/topology/sphere.jhp)은 네 변이 모두 상수인 정사각형의
예입니다. [두 기본군](algebra.md#기점이-있는-임의의-타입의-기본군)을 비교하면
토러스에서는 ℤ × ℤ를, 구면에서는 자명군을 얻습니다.

## 매개변수와 귀납 가설

매개변수는 생성자의 앞쪽에 명시하는 인자입니다. 패턴은 필드와 차원만 바인딩합니다.
각 재귀 필드는 필드 순서대로 귀납 가설을 하나씩 제공하며 `with (...)`로 받을 수
있습니다.

```jihoop check
import "@libmath/foundations/proposition.jhp" { IsProp }

hit Mere(A: Type) {
    wrap(x: A): Mere(A)
    squash(x: Mere(A), y: Mere(A)): Path(Mere(A), x, y)
}

def lift[A: Type, B: Type](f: A -> B, proof: IsProp(B), t: Mere(A)) -> B {
    match t {
        wrap(x) => f(x)
        squash(x, y, i) with (u, v) => proof(u, v, i)
    }
}
```

점을 만들려면 `wrap(Bool, true)`라고 씁니다. `squash`에서 `u`와 `v`는 두 재귀
인자에 대한 결과입니다. 메서드는 왼쪽 끝점에서 `u`를, 오른쪽 끝점에서 `v`를
반환해야 합니다. `B`가 명제라는 증명이 이 경로를 줍니다. 양쪽 끝에서 `u`만
반환하면 두 번째 조건을 놓치게 됩니다.

의존 버전은 [명제 절단](../../lib/libmath/foundations/truncation.jhp), 자오선의
타입족은 [현수](../../lib/libmath/foundations/suspension.jhp), 스팬의 사상에 따라
끝점이 달라지는 경우는 [푸시아웃](../../lib/libmath/foundations/pushout.jhp)을
참고하세요. [두 원 붙이기](eight.md#실제-원-두-개-붙이기)에서는 푸시아웃으로 8자
공간을 복원하고 그 기본군을 계산합니다.

## 계산과 적용 범위

- 선언은 `Type`에 속하며 생성자 필드는 작아야 합니다. 각 생성자는 중첩된 `Path`나
  `PathP` 안에서도 원래 매개변수를 적용한 해당 타입족을 반환해야 합니다. 필드는
  앞선 비재귀 필드에 의존할 수 있습니다. 직접 재귀 필드는 그 타입족이나
  [상호 귀납 블록](families.md)의 다른 구성원에 새 인덱스를 줄 수 있습니다.
  [중첩 재귀](nested.md)는 `List(Tree(A))` 같은 필드도 지원합니다. 인덱스가 없는
  단일 타입에서는 [재귀 경로 필드](quotients.md#재귀-경로-필드)가 앞선 두 직접
  입력을 이을 수 있습니다. 그룹마다 최대 128개 생성자를 허용합니다.
- 경계는 앞선 생성자, 재귀 입력, 형식적인 인덱스 강제 변환과 이 항들의 동질 합성을
  쓸 수 있습니다. 상호 귀납 블록에서 검사기는 의존 관계 순으로 생성자를
  정렬합니다. 경로를 포함한 모든 생성자에 메서드가 필요하며 순서는 자유입니다. 각
  필드를 바인딩한 뒤 경로 한 겹마다 차원을 하나씩 바인딩합니다. 쓰지 않는
  바인더에는 `_`를 씁니다. 빈 매칭이나 첫 메서드가 재귀적인 경우에는 기대 결과
  타입이나 `return` 절이 필요합니다.
- [제거](../../compiler/cubical/eliminate.jhp)는 열린 셀과 동질 상자에서
  계산됩니다. 재귀자는 밑면과 옆면에 사상을 적용한 뒤 고정된 목표 타입에서
  `hcomp`를 만듭니다. 의존 제거자는 원래의 채움 항을 따라 동기 안에서 `comp`를
  씁니다. 매칭을 검사할 때 이 선택을 기록합니다. 기존 의존 제거자의 동기를 상수로
  특수화해도 `comp` 규칙은 유지됩니다. 두 특수화 순서와 합성 경로를 면에 쓰는
  정육면체는 [경로 필드 테스트](../../tests/pathfields.jhp)를 참고하세요.
- [합성](../../compiler/cubical/hitbox.jhp)은 매개변수의 변화를 따라 의존 관계
  순으로 필드를 옮깁니다. 계산한 끝점이 들어간 면에는 보정용 상자가 필요할 수
  있습니다. 규칙은
  [Coquand, Huber와 Mörtberg의 논문 3.2~3.4절](https://arxiv.org/abs/1802.01170)을
  따릅니다. 빈 상자를 포함한 형식적 상자가 정규형에 남을 수 있습니다. `Nat`처럼 점
  생성자와 이산 필드만 있는 닫힌 타입에는 이산 자료의 상수 합성 규칙을 씁니다.
- 컴파일러는 논리 영역에서만 고차 귀납 타입을 허용합니다. 내부 고차 계산이
  정규화되면 일반 코드에서 불 값이나 페이로드가 없는 합 타입을 다루는 검사된
  정의를 호출할 수 있습니다.
  [큐비컬 검사기의 한도와 신뢰 가정](cubical.md#적용-범위와-신뢰)이 적용됩니다.

## 독립 검증

[CheckHit.agda](../../tests/CheckHit.agda)는 원, 감김수와 토러스에 관한 논증을
[Cubical Agda](https://agda.readthedocs.io/en/stable/language/cubical.html#higher-inductive-types)로
옮긴 것입니다. [CheckUa.agda](../../tests/CheckUa.agda)의 동치 구성을 사용합니다.
두 모듈 모두 `--safe`를 켜고 Agda 내장 모듈만 사용합니다. 이 선택적 검증은 Agda
2.8.0으로 시험했습니다.

```sh
mkdir -p out/agda
cp tests/CheckUa.agda tests/CheckHit.agda out/agda/
(cd out/agda && agda --no-libraries --ignore-interfaces CheckHit.agda)
```

번역은 손으로 작성했습니다. 이를 검사하면 수학적 논증에 대한 독립적인 근거를
얻습니다. jihoop 검사기와 컴파일러의 정확성은 아직 형식적으로 증명되지 않았습니다.
