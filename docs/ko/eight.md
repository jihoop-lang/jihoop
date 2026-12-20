# 8자 공간의 기본군

두 원이 한 점을 공유합니다. 그 점에서 출발해 첫 번째 원을 돌고 두 번째 원을
돕니다. 순서를 바꾸면 다른 루프의 동치류를 얻습니다.
[증명](../../lib/libmath/topology/eightgroup.jhp)은 π₁(S¹ ∨ S¹)을 두 생성자 위의
자유군과 동일시합니다. 두 루프가 기점을 고정한 채로 같은 동치류를 나타내는지도
판정합니다.

$$
\pi_1(S^1\vee S^1)\cong F(a,b),\qquad ab\ne ba.
$$

## 단어로 실험하기

소문자 `a`와 `b`는 두 순방향 루프를 가리킵니다. 대문자 `A`와 `B`는 반대로 돕니다.
인자마다 별개의 단어를 입력합니다. 결과가 빈 단어이면 프로그램은 `1`을 출력합니다.

```sh
./dev
out/jihoop check lib/libmath/topology/eightgroup.jhp
out/jihoop run examples/eight.jhp -- ab ba abBA abAB aBbAba
```

```text
ab -> ab
ba -> ba
abBA -> 1
abAB -> abAB
aBbAba -> ba
```

`abBA`에서는 가운데 두 글자가 상쇄되어 `aA`가 남고 이 둘도 상쇄됩니다. 교환자
`abAB`에는 이웃한 역원 쌍이 없습니다. 두 단어 모두 각 원에서의 총감김수는 0입니다.

아래 jihoop 블록 중 하나를 `demo.jhp`로 저장하고 `jihoop check demo.jhp`를
실행하세요. 테스트 모음에서도 모든 블록을 검사합니다.

## 단어와 군 연산

[Spelling](../../lib/libmath/algebra/word.jhp)은 `blank`와 `snoc`로 만듭니다. 마지막
글자를 바로 읽을 수 있습니다. 글자를 넣을 때 마지막 글자의 역원이면 마지막 글자를
빼고, 아니면 새 글자를 뒤에 붙입니다.

`Word`는 철자열과 `Reduced`의 증명을 쌍으로 묶습니다. 매 단계에서 앞부분이 기약
형태여야 하고 마지막 글자를 넣었을 때 그 글자가 남아야 합니다. 철자열의 동등성을
판정할 수 있으므로 [헤드베리 정리](../../lib/libmath/foundations/decidable.jhp)에
따라 철자열은 집합입니다. 따라서 `Reduced`의 임의의 두 증명이 일치하며 `wordExt`는
철자열의 등식을 단어의 등식으로 들어 올립니다.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { generatorA }
import "@libmath/algebra/word.jhp" {
    NegB, PosA, PosB, Spelling, Word, blank, normalize, normalizeReduced, snoc, wordExt
}

def walk : Spelling { snoc(snoc(snoc(blank, PosA), PosB), NegB) }

theorem shortened : Path(Word, normalize(walk), generatorA) {
    wordExt(normalize(walk), generatorA, refl)
}

theorem alreadyReduced(x: Word) -> Path(Word, normalize(fst(x)), x) {
    normalizeReduced(fst(x), snd(x))
}
```

`walk`의 철자열은 계산으로 `a`가 됩니다. 두 기약성 증명은 서로 다른 순서로 글자를
넣어 얻었습니다. `wordExt`는 철자열에 대해서만 `refl`을 사용합니다.

곱셈은 왼쪽 단어에서 시작해 오른쪽 단어의 글자를 순서대로 넣습니다. 역원을 취할
때는 순서를 뒤집고 각 글자의 방향도 뒤집습니다. 핵심 보조정리 `readRun`은 역원
쌍의 작용이 서로 상쇄되면 단어를 약분해도 작용의 결과가 같다고 말합니다. 이를
글자를 넣는 연산에 적용하면 결합 법칙을 증명합니다. 임의의 군의 곱셈에 적용하면
단어의 값매김이 곱을 보존함을 증명합니다.

## 경로 읽고 그리기

[FigureEight](../../lib/libmath/topology/eight.jhp)에는 점 `crossing`과 두 루프
`loopA`, `loopB`가 있습니다. 타입족
[EightCover](../../lib/libmath/topology/eightcover.jhp)의 `crossing`에서의 올은
`Word`입니다. 각 루프를 따라 `ua`는 해당 글자를 넣는 순열을 타입 사이의 경로로
바꿉니다. 빈 단어를 운반하면 루프를 읽습니다. 단어를 그릴 때는 왼쪽부터 오른쪽으로
글자를 따라갑니다.

```jihoop check
import "@libmath/algebra/word.jhp" { NegB, PosA, Spelling, blank, snoc }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/eight.jhp" { EightLoops, crossing, loopA, loopB }
import "@libmath/topology/eightcover.jhp" { decodeEncodeEight, readLoop, traceWord }

def route : EightLoops { concat(loopA, crossing, sym(loopB)) }

theorem readRoute : Path(Spelling, fst(readLoop(route)),
    snoc(snoc(blank, PosA), NegB)) { refl }

theorem drawAgain(p: EightLoops) -> Path(EightLoops, traceWord(readLoop(p)), p) {
    decodeEncodeEight(crossing, p)
}
```

두 역법칙은 임의의 경로와 단어에 적용됩니다. 첫 방향에서 `decodeEight`는 모든
끝점에서 동작합니다. 두 루프의 경우에는 역방향 글자를 그린 뒤 순방향 글자를 그리면
서로 상쇄되는 성질을 씁니다. 경로를 시작점으로 수축해 `decodeEncodeEight`를
증명합니다. 반대 방향에서는 `followSpell`이 임의의 시작 단어에서의 운반을 계산하고
`normalizeReduced`가 각 기약 단어를 그대로 둡니다.

절단을 취하기 전에 이미 `eightLoopEquiv`를 얻습니다. `eightBasedEquiv`에서는
증명을 모든 끝점으로 확장합니다. 모든 올은 집합이고, 디코딩한 각 경로를 들어
올리면 덮개의 전체 공간을 교차점에서의 빈 단어로 수축할 수 있습니다.

```jihoop check
import "@libmath/foundations/contractible.jhp" { IsContr }
import "@libmath/foundations/sets.jhp" { IsSet }
import "@libmath/topology/eight.jhp" { FigureEight }
import "@libmath/topology/eightcover.jhp" { EightCover, eightPathsSet, universalCoverContr }

theorem totalSpace : IsContr(Sigma(t: FigureEight, EightCover(t))) {
    universalCoverContr
}

theorem allPathSpaces(x: FigureEight, y: FigureEight)
    -> IsSet(Path(FigureEight, x, y)) { eightPathsSet(x, y) }
```

## 루프에서 기본군으로

[일반 정의](../../lib/libmath/topology/fundamental.jhp)는 루프 공간의 집합 절단을
취합니다. 여기서는 `eightLoopsSet` 덕분에 절단을 생략할 수 있습니다.
`readLoopConcat` 증명은 경로 잇기를 단어의 곱셈과 동일시합니다. 이어서 군의
유니밸런스로 `eightGroupPath`를 얻습니다.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { freeGroup }
import "@libmath/algebra/group.jhp" { mul }
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/word.jhp" { Word }
import "@libmath/foundations/decidable.jhp" { Decidable }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/topology/eight.jhp" { EightLoops, FigureEight, crossing }
import "@libmath/topology/eightgroup.jhp" {
    EightPi1, classA, classB, decideEightLoop, eightGroup, eightOrderMatters, eightPi1Iso
}
import "@libmath/topology/fundamental.jhp" { Pi1, fundamentalGroup }

def result : GroupIso(Pi1(FigureEight, crossing), Word,
    fundamentalGroup(FigureEight, crossing), freeGroup) { eightPi1Iso }

theorem noExchange
    : Path(EightPi1, mul(eightGroup, classA, classB), mul(eightGroup, classB, classA)) -> Empty {
    eightOrderMatters
}

theorem sameTrip(p: EightLoops) -> Decidable(Path(EightLoops, p, refl(crossing))) {
    decideEightLoop(p, refl)
}
```

판정 절차는 기약 철자열을 비교합니다. 긍정적인 답에는 경로가, 부정적인 답에는
제시된 임의의 경로에서 `Empty`로 가는 함수가 들어 있습니다. 닫힌 입력에서 판정
결과가 계산되면 `verdictTrue`나 `verdictFalse`를 `refl`과 함께 써서 이 증거를
꺼내세요. `decideEightClass`는 임의의 동치류에서도 동작합니다.

## 생성자 두 개와 관계식이 없는 군

**임의의** 군 G에 대해 두 루프의 동치류에서 값을 구하면 동치 Hom(π₁(S¹ ∨ S¹), G) ≃
G × G를 얻습니다. 역방향은 단어의 값을 계산해 두 원소의 쌍을 확장합니다.
역법칙에는 곱셈 보존의 증명까지 들어 있습니다. 기약 단어에 대해서만 같은 내용을
기술한 정리가 [freeUniversal](../../lib/libmath/algebra/freegroup.jhp)입니다.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { freeGroup, generatorA, generatorB, mulWord }
import "@libmath/algebra/group.jhp" { Group, mul }
import "@libmath/algebra/grouphom.jhp" { GroupHom }
import "@libmath/algebra/word.jhp" { Word }
import "@libmath/foundations/product.jhp" { Prod }
import "@libmath/topology/eightgroup.jhp" {
    EightPi1, classA, classB, eightGroup, eightHom, eightUniversal
}

def allMaps[A: Type](G: Group(A))
    -> Equiv(GroupHom(EightPi1, A, eightGroup, G), Prod(A, A)) {
    eightUniversal(G)
}

def swap : GroupHom(EightPi1, Word, eightGroup, freeGroup) {
    eightHom(freeGroup, generatorB, generatorA)
}

theorem swapped : Path(Word, fst(swap)(mul(eightGroup, classA, classB)),
    mulWord(generatorB, generatorA)) { refl }
```

## 실제 원 두 개 붙이기

[Wedge](../../lib/libmath/topology/wedge.jhp)는 `One`에서 `Circle`로 가는 두 기점
포함 사상의 푸시아웃을 사용합니다. 두 원을 잇는 경로를 한 점으로 줄이면 두 루프로
표현한 공간이 됩니다. 반대 방향에서는 `slideRight`가 그 경로를 따라 오른쪽 루프의
기점을 옮깁니다. 두 호모토피 모두 선택한 왼쪽 기점을 고정하므로 기본군 위에도 서로
역인 사상을 유도합니다.

```jihoop check
import "@libmath/algebra/freegroup.jhp" { freeGroup, generatorB }
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/word.jhp" { Word }
import "@libmath/topology/eight.jhp" { FigureEight }
import "@libmath/topology/fundamental.jhp" { Pi1, fundamentalGroup, loopClass }
import "@libmath/topology/wedge.jhp" {
    Wedge, wedgeB, wedgeBase, wedgeEquiv, wedgeGeneratorB, wedgePi1Iso
}

def sameSpace : Equiv(Wedge, FigureEight) { wedgeEquiv }

def wedgeResult : GroupIso(Pi1(Wedge, wedgeBase), Word,
    fundamentalGroup(Wedge, wedgeBase), freeGroup) { wedgePi1Iso }

theorem rightGenerator : Path(Word,
    fst(fst(wedgeResult))(loopClass(Wedge, wedgeBase, wedgeB)), generatorB) {
    wedgeGeneratorB
}
```

## 정사각형 채우기

[attachSquare](../../lib/libmath/topology/abelianization.jhp)는 두 루프를 토러스의
경선과 위선으로 보냅니다. 토러스의 정사각형 덕분에 두 루프의 순서를 바꿔도 됩니다.
유도 사상 `eightDegrees`는 부호 있는 감김수를 기록하며 교환자를 0으로 보냅니다.
`countLetters`는 모든 동치류에 대해 이 값이 부호 있는 글자의 합과 같음을 보입니다.

```jihoop check
import "@libmath/algebra/group.jhp" { AbelianGroup, unit }
import "@libmath/algebra/grouphom.jhp" { GroupHom }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/topology/abelianization.jhp" {
    attachSquare, eightAbelianization, filledCommutator
}
import "@libmath/topology/eight.jhp" { FigureEight, crossing }
import "@libmath/topology/eightgroup.jhp" {
    EightPi1, eightCommutator, eightCommutatorNontrivial, eightGroup
}
import "@libmath/topology/fundamental.jhp" { loopClass, mapLoop }
import "@libmath/topology/torus.jhp" { origin }
import "@libmath/topology/torusgroup.jhp" { Lattice, TorusLoops, latticeGroup }

theorem beforeFilling
    : Path(EightPi1, loopClass(FigureEight, crossing, eightCommutator), unit(eightGroup)) -> Empty {
    eightCommutatorNontrivial
}

theorem afterFilling
    : Path(TorusLoops, mapLoop(attachSquare, crossing, eightCommutator), refl(origin)) {
    filledCommutator
}

def factor[A: Type](D: AbelianGroup(A))
    -> Equiv(GroupHom(Lattice, A, latticeGroup, fst(D)),
             GroupHom(EightPi1, A, eightGroup, fst(D))) {
    eightAbelianization(D)
}
```

모든 아벨군을 목표로 할 때 `eightDegrees`를 앞에 합성하는 연산은 동치입니다.
준동형을 분해하려면 정수 쌍을 첫 생성자의 거듭제곱 다음에 둘째 생성자의 거듭제곱을
놓은 단어로 들어 올립니다. 이렇게 하면 바탕 집합 위에서 단면을 얻습니다. 북쪽으로
한 걸음, 동쪽으로 한 걸음을 각각 들어 올리면 `ba`입니다. 두 걸음의 합을 들어
올리면 `ab`입니다. 따라서 `liftIsNotHom`은 이 단면이 곱셈을 보존하지 않음을
보입니다. 목표 아벨군에서는 `swapMiddle`로 가운데 인수들의 순서를 바꿀 수 있어
결과 사상이 곱셈을 보존합니다. 두 생성자에서 값이 같음을 이용해 분해를 증명하며
`degreesLift`로 유일성을 증명합니다.

## 검증 범위

[stackCorrect](../../lib/libmath/topology/wordstack.jhp)는 두 글자를 상쇄하는 유한한
표로 접은 결과와 `normalize`의 철자열이 같음을 증명합니다.
[예제](../../examples/eight.jhp)는 네이티브 바이트 스택에서 이 표를 호출합니다.
구문 분석, 메모리 접근과 기계어는 별도로 시험합니다.
[테스트](../../tests/eightgroup.jhps)는 실행 파일의 결과를 역원 쌍을 반복해서 지운
결과와 비교하고 생성한 경로 식, 역원, 판정과 토러스의 두 좌표를 검사합니다.

`./dev test --agda`는 [자유군](../../tests/CheckFreeGroup.agda),
[덮개와 기본군](../../tests/CheckEight.agda),
[푸시아웃](../../tests/CheckWedge.agda),
[아벨화](../../tests/CheckAbelianization.agda)를 Cubical Agda로 독립적으로 옮긴
파일을 검사합니다. 검증 범위는 수학적 내용입니다. jihoop 커널과 컴파일러 자체는
아직 검증되지 않았습니다.
