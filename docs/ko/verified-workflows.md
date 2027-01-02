# 콜백에서 증명 재사용까지

측정값 중 기준치를 넘은 값이 몇 개인지 세어 봅시다. 먼저 결과가
슬라이스 길이 이내인지 검사합니다. 측정값이 정렬되어 있다면 순차 탐색을
이진 탐색으로 바꾸고, 조건을 만족한 값들 중 하나를 가리키는 인덱스의
범위 증명도 재사용할 수 있습니다.

## 캡처한 기준치로 개수 세기

```jihoop run
import std.slice { count }

fn above(xs: []i64, limit: i64) -> i64
    ensures 0 <= result <= xs.len
{
    xs |> count(fn x => x > limit)
}

println(above([1, 2, 2, 3, 5, 6], 2))
```

실행하면 `3`이 나옵니다. 빈 슬라이스나 중복된 값이 들어와도, `limit`에
어떤 부호 있는 64비트 정수를 넣어도 계약이 성립합니다. 컴파일러는 이 조건에
맞게 반복문을 특수화하고 캡처한 기준치를 별도 입력으로 받아, 추론한 범위에
결과가 들어오는지 증명합니다. 하한을 `0 < result`로 바꾸면 증명에 실패합니다.
빈 슬라이스만 생각해 봐도 이유를 알 수 있습니다.

저장소 루트에서 [조건이 두 개인 예제](../../examples/verified_count.jhp)를
실행해 보세요. 필요하면 먼저 [컴파일러를 빌드](bootstrap.md)합니다.

```sh
out/jihoop run examples/verified_count.jhp
out/jihoop check --explain examples/verified_count.jhp
```

두 특수화 모두에서 `inferred and proved`를 찾아보세요. 첫 번째 조건은
기준치 하나를, 두 번째 조건은 하한과 상한을 캡처합니다.
[콜백의 효과 예제](../../examples/callback_effects.jhp)에서는 정렬 여부를
한 번 확인한 뒤 읽기만 하는 순회를 마치고도 그 사실을 이용합니다.
슬라이스를 수정할 수 있는 함수를 호출하면 그 사실이 더는 성립하지
않을 수 있습니다.

## 순차 탐색을 이진 탐색으로 바꾸기

[두 구현](../../examples/count_equivalence.jhp) 모두 `sorted(xs)`를
요구합니다. 둘 다 `xs.len - result` 앞에 있는 값은 모두 `k` 이하이고
그 위치부터 끝까지는 모두 `k`보다 크다는 사실을 증명합니다. 첫 구현은
조건을 만족하는 값을 하나씩 셉니다. 두 번째 구현은 길이에서
`upper_bound(xs, k)`를 뺍니다. 이때 `lower_bound`를 쓰면 `k`와 같은
값까지 세게 됩니다.

두 경계가 다르다면 작은 쪽 경계에 있는 값이 두 조건을 동시에 만족해야
합니다. `same_count` 정리는 `contract at [cut(n, x), cut(n, y)]`로
두 경계에서 각 계약을 적용해 모순을 얻습니다. 경계가 슬라이스 끝과
같아도 구간 조건 덕분에 범위 밖의 값을 읽을 필요가 없습니다.

호출자가 기존 개수 `x`보다 작은 순번 `r: Fin(x)`를 갖고 있다고 합시다.
`move_rank`는 `same_count`가 증명한 등식과 `castFin`으로 새 개수에
맞는 `Fin(y)`를 만듭니다. `rank_unchanged`는 순번의 숫자 자체가
유지됨을 증명합니다. 일반적인 타입족 `P`에 대해서는 `reuse`가
`P(x)`의 값을 `P(y)`로 옮깁니다. [슬라이스 증명서](kernel.md)와
[이동 라이브러리](../../lib/std/verified/transport.jhp)를 참고하세요.

## 두 가지 증명 다시 검사하기

검사하려는 소스에서 추출한 Core와 목표를 기준으로 보관하세요.
첫 번째 검사는 프로그램의 검증 조건을 확인합니다. 두 번째 검사는
큐비컬 증명을 확인하고 각 정리가 원래 목표와 일치하는지 대조합니다.

```sh
out/jihoop build jproof --offline
out/jihoop check --vc-core out/count.jvir examples/count_equivalence.jhp
out/jihoop check --vc-proof out/count.jvc examples/count_equivalence.jhp
out/jproof out/count.jvc out/count.jvir
out/jihoop check --cubical-goals out/count.jgoals examples/count_equivalence.jhp
out/jihoop check --cubical-proof out/count.jcube examples/count_equivalence.jhp
out/jproof out/count.jcube out/count.jgoals
out/jihoop check --trust-summary examples/count_equivalence.jhp
```

`matched expected Core`와 `matched expected cubical goals`가 출력되는지
확인하세요. 마지막 명령은 각 정리가 어떤 규칙에 의존하는지 보여 줍니다.
소스를 Core와 목표로 옮기는 과정에서는 여전히 컴파일러를 신뢰합니다.
[최적화한 Core 프로그램](optimization.md)의 동작은 별도로 검사합니다.

## 처음으로 다른 위치 찾기

[공통 접두 구간 예제](../../examples/verified_common_prefix.jhp)에서는
읽기 전용 슬라이스 두 개를 비교합니다. 두 슬라이스의 길이가 다르거나
일부가 겹쳐도 됩니다.
`common_prefix`는 앞에서부터 값이 같은 구간의 길이 `i`와 더 짧은 입력의
길이 `end`를 `[i, end]`로 반환합니다. 반복문은 `i` 앞의 값이 모두 같다는
불변식을 유지합니다. 계약의 마지막 `forall`은 `end` 미만인 위치만 다루며
그 범위에 `i`가 있으면 두 값이 달라야 한다고 명시합니다. 덕분에 입력
범위를 벗어나지 않고 더 긴 공통 접두 구간이 없음을 증명합니다.

예제를 실행하고 앞에서 빌드한 검사기로 증명을 다시 확인해 보세요.

```sh
out/jihoop run examples/verified_common_prefix.jhp
out/jihoop check --vc-core out/prefix.jvir examples/verified_common_prefix.jhp
out/jihoop check --vc-proof out/prefix.jvc examples/verified_common_prefix.jhp
out/jproof out/prefix.jvc out/prefix.jvir
```

실행하면 `[2, 3]`과 `1 -1 0`이 차례로 나옵니다. 첫 번째 비교에서 서로
다른 두 값은 부호 있는 64비트 정수의 최댓값과 최솟값입니다. `compare`는
`i < end`로 두 값을 안전하게 읽을 수 있음을 증명하고, 오버플로를 피하려고
두 값을 직접 비교합니다. `i == end`이면 길이로 순서를 정합니다. 앞부분이
같으면 짧은 쪽이 먼저 오고, 빈 입력 두 개는 서로 같습니다.

## 필요한 성질로 예제 찾기

| 증명하거나 확인할 성질 | 예제 |
| --- | --- |
| 정렬되지 않은 입력에서 중복까지 세고 각 값이 복사된 위치 찾기 | [개수 세기와 필터링](../../examples/count_filter.jhp)에서 두 반복문이 각 위치까지 처리한 결과를 비교합니다. |
| 최댓값이 입력 원소나 초깃값 중 하나임을 증명하기 | [왼쪽 폴드](../../examples/fold_maximum.jhp)에서 누산기 불변식과 구간 귀납법을 사용합니다. |
| 두 번 수행하던 변환을 한 번에 처리하고 각 출력값 유지하기 | [두 map 합치기](../../examples/verified_map_fusion.jhp)는 최종 출력만 관찰하는 호출자에게 적용됩니다. |
| 구체적인 타입과 조건별로 검사하기 | [제네릭 함수](../../examples/verified_specializations.jhp)와 [부호 있는 정수의 술어](../../examples/verified_predicates.jhp)에서 각각의 증명서를 이용합니다. |
| 유한한 레코드와 합 타입에 대한 콜백 검사하기 | [Option과 Result](../../examples/verified_option.jhp), [레코드 캡처](../../examples/finite_callbacks.jhp)에서 가능한 값을 열거합니다. |
| 실행 중에 콜백을 저장하거나 지역 값 빌리기 | [복사하는 캡처](../../examples/closures.jhp)와 [빌리는 캡처](../../examples/borrowed_closures.jhp)의 수명 규칙을 비교합니다. |
| 재귀적인 자료형의 법칙 증명하기 | [인덱스가 있는 타입의 귀납법](../../examples/indexed_induction.jhp)은 누산기를 일반화합니다. [함자 법칙](functors.md)은 항등과 합성 증명을 재사용합니다. |

[검증된 컬렉션 연산](symbolic.md)은 `i64` 슬라이스를 다루며 컴파일
시점에 콜백을 받습니다. 실행 중에 전달하는 클로저는 기호 검증에 필요한
함수 본문이 컴파일 시점에 정해지지 않을 수 있습니다. 컴파일러가 추적할
수 있는 효과와 저장 공간의 범위는 [언어 안내서](language.md)를 참고하세요.
