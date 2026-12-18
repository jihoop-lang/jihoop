# 범주와 요네다 보조정리

`Hom(−, a)`에서 전층 `P`로 가는 자연변환은 `a`의 항등사상을 어디로
보내는지만 알면 완전히 결정됩니다. [요네다 보조정리](../../lib/libmath/category/yoneda.jhp)는
다음 동치를 줍니다.

$$
\operatorname{Nat}(\operatorname{Hom}(-,a),P)
\simeq P(a).
$$

정방향 사상은 자연변환 $\alpha$를 $\mathrm{id}_a$에서 평가합니다.
역방향 사상은 $u\in P(a)$를 받아 각 화살표 $f:x\to a$를 $P(f)(u)$로
보냅니다. [배선을 바꿔 가며](https://jihoop-lang.github.io/jihoop/?example=yoneda#playground)
두 전등의 상태를 확인해 보세요.

저장소 최상위 디렉터리에서 증명을 검사하고 [전등 두 개 예제](../../examples/yoneda.jhp)를
실행할 수 있습니다.

```sh
./dev
out/jihoop check lib/libmath/category/yoneda.jhp
out/jihoop run examples/yoneda.jhp
```

```text
identity    on   off
swap        off  on
both left   on   on
both right  off  off
```

소켓이 두 개 있습니다. 배선은 각 전등을 어느 소켓에 연결할지 정합니다.
프로그램은 항등 배선에서 관찰한 두 상태만 저장한 뒤 위 동치의 역방향을
사용해 네 행을 모두 계산합니다.

아래 jihoop 예제는 각각 독립적입니다. 하나씩 `demo.jhp`로 저장하고
`jihoop check demo.jhp`를 실행해도 됩니다.

## 화살표와 제한

[Category.{o, h}(O)](../../lib/libmath/category/category.jhp)에서 대상 타입 `O`는
`Type.{o}`에, 사상 집합은 `Type.{h}`에 속합니다. 두 수준이 모두 0이면
`Category(O)`로 씁니다. 대상 타입에는 고차 경로가 있을 수 있으며 동형과
대상 사이의 경로가 대응해야 한다는 조건은 없습니다. 호모토피 타입 이론의
용어로는 전범주입니다.

`f : x → y`와 `g : y → z`에 대해 `compose(C, x, y, z, f, g)`는
`g ∘ f`를 뜻합니다. `idThen`, `thenId`, `catAssoc` 경로가 이 인자 순서로
범주 법칙을 표현합니다. [함자](../../lib/libmath/category/functor.jhp)는 대상과
화살표에 대한 두 사상, 그리고 항등사상과 합성을 보존한다는 증명을 묶습니다.
`Functor.{a, u, b, v}`는 출발 범주의 두 수준과 도착 범주의 두 수준을
차례로 받습니다. `FunctorOn`은 대상 사상을 먼저 고정합니다.

[전층](../../lib/libmath/category/presheaf.jhp)은 각 대상에 집합 `sections(C, P, x)`를
대응시킵니다. `Presheaf.{o, h, v}(C)`의 세 번째 수준은 이 집합이 속한
우주를 지정합니다. 화살표 `f : x → y`는 제한을 통해 반대 방향으로
작용합니다. 이 연산을 `P(f)`라 쓰면 `P(g ∘ f) = P(f) ∘ P(g)`입니다.
표현 가능 전층 `Y(a) = Hom(−, a)`에서 제한은 `h : y → a`를
`h ∘ f : x → a`로 보냅니다.

`setValued`는 전층을 `opCategory(C)`에서 `allSets`로 가는 함자로
나타냅니다. `fromSetFunctor`는 함수의 경로를 단면에 적용해 점별 법칙을
복원합니다. `asTransformation`과 `asNatTrans`는 자연변환에 같은 일을
합니다. `presheafEquiv`와 `natTransEquiv`의 양방향 역법칙은 모두 계산으로
성립합니다.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, compose }
import "@libmath/category/presheaf.jhp" { restrict }
import "@libmath/category/yoneda.jhp" { representable }

theorem precompose[O: Type](C: Category(O), x: O, y: O, a: O,
    f: Hom(C, x, y), h: Hom(C, y, a))
    -> Path(Hom(C, x, a), restrict(C, representable(C, a), x, y, f, h),
        compose(C, x, y, a, f, h)) { refl }
```

## 모든 성분 복원하기

자연변환 $t$와 단면 $u$에 대한 두 사상은 다음과 같습니다.

$$
\begin{aligned}
\operatorname{eval}(t) &= t_a(\mathrm{id}_a),\\
\operatorname{lift}(u)_x(f) &= P(f)(u).
\end{aligned}
$$

`t : NatTrans(C, Y(a), P)`는 성분 함수 `fst(t)`와 자연성 증명 `snd(t)`의
쌍입니다. 정방향 `yonedaEval`은 `tₐ(idₐ)`를 돌려줍니다. 역방향
`yonedaLift`는 단면 `u : P(a)`가 주어지면 `f : x → a`를 `P(f)(u)`로
보냅니다. 제한의 합성 법칙으로부터 자연성이 따릅니다.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, catId }
import "@libmath/category/presheaf.jhp" { NatTrans, Presheaf, restrict, sections }
import "@libmath/category/yoneda.jhp" { representable, yoneda, yonedaEta }

theorem classify[O: Type](C: Category(O), a: O, P: Presheaf(C))
    -> Equiv(NatTrans(C, representable(C, a), P), sections(C, P, a)) {
    yoneda(C, a, P)
}

theorem recover[O: Type](C: Category(O), a: O, P: Presheaf(C),
    t: NatTrans(C, representable(C, a), P), x: O, f: Hom(C, x, a))
    -> Path(sections(C, P, x), restrict(C, P, x, a, f, fst(t)(a, catId(C, a))), fst(t)(x, f)) {
    path i => fst(yonedaEta(C, a, P, t, i))(x, f)
}
```

- `yonedaBeta`는 항등사상을 따라 단면을 제한한 뒤 `restrictId`를 적용합니다.
- `yonedaEta`는 `f`와 `idₐ`에서 자연성을 사용해
  `P(f)(tₐ(idₐ)) = tₓ(idₐ ∘ f) = tₓ(f)`를 얻습니다.
  `natExt`는 이 등식들을 자연변환 전체 사이의 경로로 합칩니다.
  각 단면 집합 안의 경로 타입은 명제이므로 증명 필드도 일치합니다.

동치 자체도 두 인자 모두에 대해 자연스럽습니다. `yonedaNaturalObject`는
`f : a → b`를 따른 제한과 `Y(f)`를 앞에 합성하는 연산이 같음을 보입니다.
`yonedaNaturalPresheaf`는 자연변환 `P → Q`를 적용하는 연산이 평가와
가환함을 보입니다. 역방향의 대응하는 식은 `yonedaLiftNaturalObject`와
`yonedaLiftNaturalPresheaf`에 있습니다. 공변 형태가 필요하면
`P : Presheaf(opCategory(C))`와 함께 `yoneda(opCategory(C), a, P)`를
사용하세요.

## 자연성이 필요한 이유

예제의 범주는 대상이 하나이고 모든 `Bool → Bool` 함수가 화살표입니다.
자연변환은 배선 `h`를 `neg ∘ h`로 보냅니다. `h ∘ neg`로 바꿔도
항등 배선에서는 같은 답을 얻습니다. 하지만 두 전등을 왼쪽 소켓에
연결하면 두 규칙이 다른 결과를 냅니다. 두 번째 규칙이 자연변환이 될
수 없다는 증명입니다.

```jihoop check
import "@libmath/category/category.jhp" { Category, catId, setCategory }
import "@libmath/category/presheaf.jhp" { Components, Naturality, Presheaf }
import "@libmath/category/yoneda.jhp" { representable }
import "@libmath/foundations/decidable.jhp" { boolApart }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/foundations/sets.jhp" { boolSet }
import "@libmath/foundations/unit.jhp" { One, star }

def C : Category(One) { setCategory[One](fn x => Bool, fn x => boolSet) }
def Y : Presheaf(C) { representable(C, star) }
def wrong : Components(C, Y, Y) { fn x => fn h => fn b => h(!b) }

theorem impossible(p: Naturality(C, Y, Y, wrong)) -> Empty {
    boolApart(true, path i => p(star, star, fn b => false, catId(C, star), i, false))
}
```

## 요네다 매장

`P = Y(b)`이면 역방향 사상은 `g : a → b`를 뒤에 `g`를 합성하는
연산으로 보냅니다. 이렇게 얻는 동치 `yonedaHom`과 함자 `yonedaEmbedding`은
화살표에 똑같이 작용합니다. `yonedaFullyFaithful`은 모든 대상 쌍에서
두 역법칙을 증명합니다.

`presheafCategory`는 전층족을 받아 그 사이의 모든 자연변환을 화살표로
둡니다. `yonedaEmbedding`에서는 `a ↦ Y(a)`로 인덱스가 붙은 족을 씁니다.
같은 화살표 사상으로 전층 자체를 대상으로 갖는 `allPresheaves`에
`yonedaFunctor`를 정의할 수 있습니다. 작은 범주에서 출발하면 이 전층
범주의 대상은 `Type1`에, 화살표는 `Type`에 속합니다.

```jihoop check
import "@libmath/category/category.jhp" { Category }
import "@libmath/category/functor.jhp" { FullyFaithful }
import "@libmath/category/presheaf.jhp" { Presheaf, allPresheaves }
import "@libmath/category/yoneda.jhp" { yonedaFunctor, yonedaFunctorFullyFaithful }

theorem embedding[O: Type](C: Category(O))
    -> FullyFaithful.{0, 0, 1, 0}[O, Presheaf(C)](C, allPresheaves(C), yonedaFunctor(C)) {
    yonedaFunctorFullyFaithful(C)
}
```

더 일반적으로 `yoneda(C, a, P)`는 사상 집합과 같은 우주에 값을 갖는
전층을 받습니다. [단면 예제](geometry.md#기저-열린집합에서-층까지)에서는
세 수준이 모두 1입니다.

정수의 덧셈군과 원소가 두 개인 체의 덧셈군으로 만든
[군 범주](../../lib/libmath/category/groupcategory.jhp)를 생각해 봅시다.
부호 있는 정수의 홀짝을 구하는 함수가 두 표현 가능 전층 사이의
자연변환을 줍니다.

```jihoop check
import "@libmath/algebra/f2.jhp" { f2Add }
import "@libmath/algebra/group.jhp" { Group }
import "@libmath/algebra/intgroup.jhp" { integerGroup }
import "@libmath/algebra/parity.jhp" { oddInt, parityHom }
import "@libmath/category/category.jhp" { Category }
import "@libmath/category/groupcategory.jhp" { groupCategory }
import "@libmath/category/presheaf.jhp" { NatTrans }
import "@libmath/category/yoneda.jhp" { representable, yonedaEval, yonedaHom }
import "@libmath/data/integer.jhp" { Int }

type Index = Z | Bit
def A(x: Index) -> Type { match x { Z => Int, Bit => Bool } }
def G(x: Index) -> Group(A(x)) { match x { Z => integerGroup, Bit => fst(f2Add) } }
def C : Category(Index) { groupCategory(A, G) }

def reduce : NatTrans(C, representable(C, Z), representable(C, Bit)) {
    fst(yonedaHom(C, Z, Bit))(parityHom)
}

theorem readBack(z: Int) -> Path(Bool, fst(yonedaEval(C, Z, representable(C, Bit), reduce))(z),
    oddInt(z)) { refl }
```

[jihoop 테스트](../../tests/yoneda.jhp)는 이 준동형을 따라 술어도 제한합니다.
[CheckYoneda.agda](../../tests/CheckYoneda.agda)는 안전 모드의 Cubical Agda로
두 역법칙과 자연성, 충실충만성을 독립적으로 증명합니다.
[독립 검사](bootstrap.md#독립적인-수학-검증)에서 실행 명령과
비교 범위를 확인할 수 있습니다.
