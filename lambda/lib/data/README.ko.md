# Jihoop Lambda의 자료구조

[English](README.md) · [모듈](../../modules.ko.md) · [줄별 출현 횟수](../../examples/collections.jhl)

이 모듈들은 이전 버전을 보존하는 자료구조와 그 성질에 대한 증명을 모두
`.jhl`로 작성했습니다. 큐에 원소를 넣거나 테이블을 수정해도 원래 값과
새 값을 함께 사용할 수 있습니다. [진입 모듈](mod.jhl)에서 모든 연산과
증명을 가져오거나, 필요한 파일만 골라 가져올 수 있습니다.

## 처음 등장한 순서대로 줄별 출현 횟수 세기

리눅스에서 저장소 루트를 기준으로 드라이버를 빌드하고 예제를 실행합니다.

```sh
out/jihoop build jhl --offline -O3
out/jhl check lambda/lib/data/mod.jhl
printf 'zinc\ncopper\nzinc\n' | out/jhl run lambda/examples/collections.jhl
printf 'zinc\ncopper\nzinc\n' | out/jhl run lambda/examples/collections.jhl -- --once
printf 'zinc\ncopper\nzinc\n' | out/jhl run lambda/examples/collections.jhl -- --repeated
```

첫 실행에서는 출현 횟수와 원문을 탭으로 구분해 출력합니다.

```text
2	zinc
1	copper
```

`--once`를 쓰면 한 번 나온 copper만, `--repeated`를 쓰면 두 번 이상 나온
zinc만 남습니다. LF와 CRLF를 모두 지원하며 빈 줄과 줄바꿈 없이 끝난
마지막 줄도 셉니다. 공백과 값이 0인 바이트를 포함해 바이트 단위로 비교합니다.

테이블은 각 줄의 누적 횟수를 기록합니다. 처음 보는 줄은 큐에도 넣습니다.
표준 입력을 다 읽으면 큐를 오른쪽에서 한 번 접으면서 조건에 맞는
행만 골라 출력 형식으로 바꾸고 마지막에 문자열을 합칩니다. 변경 이력을 모두
보존합니다. 서로 다른 줄이 많은 입력에서는 반복되는 검색으로 인해
실행 시간이 줄 수의 제곱에 비례할 수 있습니다.

## 자료구조 가져오기

이 예제를 `out/total.jhl`로 저장하고
`out/jhl run --package data lambda/lib/data out/total.jhl`을 실행하면
`42`를 출력합니다.

```jhl
import "@data/mod.jhl" as d

def values(): d.Seq(U64) = d.Cons(U64, 20, d.single(22))

theorem twice(): Path(d.Seq(U64), d.reverse(d.reverse(values())), values()) =
    d.reverseTwice(values())

def main(): Bytes =
    let sum = d.foldLeft(values(), 0, λ n: U64 => λ x: U64 => n + x) in
    if sum == 42 then "42\n" else "unexpected sum\n"
```

`Cons`에는 원소 타입을 직접 넘깁니다. `single`, `reverse`, `foldLeft`는
원소 타입을 추론합니다. `d.map[U64, Bool](values(), λ n: U64 => n > 20)`처럼
대괄호 안에 타입을 명시할 수도 있습니다.

| 소스 | 연산과 검사한 성질 |
| --- | --- |
| [Option](option.jhl) | `None(A)`와 `Some(A, x)`로 값의 유무를 표현합니다. `getOr`, `mapOption`, `andThen`을 제공하며, 항등 함수를 적용해도 결과가 같음을 증명합니다. |
| [Seq](sequence.jhl) · [증명](sequence_laws.jhl) | `first`와 `find`는 옵션을 반환합니다. `append`, `reverse`, `map`, `filter`, `foldLeft`, `foldRight`를 제공합니다. 함수 합성, 두 시퀀스를 이어 붙이기 전후의 필터링과 누적 계산, 두 번 뒤집기의 성질을 증명합니다. `toList`는 내장 `List[A]`로 변환합니다. |
| [Queue](queue.jhl) · [증명](queue_laws.jhl) | `queue(A)`로 빈 큐를 만듭니다. `enqueue`와 `enqueueAll`은 뒤에 원소를 넣습니다. `contents`는 꺼낼 순서대로 나열하고 `peek`과 `dequeue`는 옵션을 반환합니다. |
| [Table](table.jhl) · [증명](table_laws.jhl) | `Blank(A)`로 빈 테이블을 만듭니다. `put`, `remove`, `alter`는 변경을 기록합니다. `lookup`은 바이트 키의 최신 변경을 읽고 `undo`는 직전 테이블을 복원합니다. |

## 큐에서 하나 꺼내기

다음 함수는 가장 먼저 들어온 원소를 반환하고, 큐가 비어 있으면 기본값을
반환합니다. `snd(item)`은 남은 큐입니다. 아래 정리는 꺼낸 원소를 남은
시퀀스 맨 앞에 붙이면 원래 순서가 복원된다는 것을 확인합니다.

```jhl
import "@data/mod.jhl" { Queue, Seq, None, Some, dequeue, contents, restore, dequeueOrder }

def oldest(q: Queue(Bytes)): Bytes =
    match dequeue(q) with None => "empty", Some(item) => fst(item) end

theorem fifo(A: Type, q: Queue(A)):
    Path(Seq(A), restore(dequeue(q)), contents(q)) = dequeueOrder(q)
```

큐의 앞부분은 꺼낼 순서대로, 뒷부분은 넣은 순서의 역순으로 저장합니다.
삽입에는 상수 시간이 걸립니다. 꺼낼 때 앞부분이 비어 있으면 뒷부분을
뒤집습니다. 매번 반환된 새 큐에서 작업을 이어 가면 원소당 분할 상환
시간은 상수입니다. 같은 이전 큐를 반복해서 조회하면 같은 뒤집기가
반복될 수 있습니다. 테이블의 `put`, `remove`, `undo`는 상수 시간 연산입니다.
조회할 때는 키의 최신 변경을 찾거나 처음에 도달할 때까지 이력을 거슬러 올라갑니다.

큐를 순회해 하나의 값을 계산할 때 `foldQueueRight(q, seed, step)`을 쓰면
`contents(q)`를 만들 필요가 없습니다. 뒷부분은 저장 순서대로 읽고 앞부분만
뒤집습니다. 두 누적 계산 모두 꼬리 재귀를 사용합니다. 줄별 출현 횟수 예제는
큐에 삽입만 하므로 앞부분이 비어 있습니다. `foldQueueOrder` 정리는 원소의
순서가 중요한 경우를 포함해 모든 큐와 누적 함수에서 이 결과가
`foldRight(contents(q), seed, step)`과 같음을 증명합니다.

아주 긴 시퀀스의 누적값을 구할 때는 `foldLeft`를 권장합니다.
`map`, `filter`, `foldRight`, `toList`는 원소마다 네이티브 스택 프레임이
필요할 수 있습니다. `foldRightViaReverse` 증명은 `reverse`와 `foldLeft`를
조합해 오른쪽에서 접는 순서를 유지하는 방법을 보여 줍니다.

`out/jihoop test --offline -O3 lambda_collections`로 라이브러리와 예제를
검사합니다. 마지막에 넣은 원소가 먼저 나온다는 주장이나 서로 다른 키에
대한 정리를 같은 키에 적용하는 시도가 거부되는지도 확인합니다.
