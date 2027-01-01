# 값은 언제까지 살아 있을까

[English](memory.md) · [자원 한도 검사](stack.ko.md) · [프로그램 실행](targets.ko.md)

값은 불변입니다. 프로그램이 참조할 수 있는 동안 계속 사용할 수 있습니다.
입력을 기다리는 콜백 안에 저장한 값도 마찬가지입니다. 할당기 선택이나
수명 표기, 직접 해제하는 연산은 없습니다.

```jhl
def remember(data: Bytes): U64 -> Bytes =
    let saved = slice(data, 1, 2) in
    λ n: U64 => slice(saved, 0, n)

def main(): Bytes =
    let original = "abcdef" in
    let saved = remember(original) in
    let edited = store(original, 2, 88) in
    saved(2) ++ " " ++ edited

theorem kept(): Path(Bytes, main(), "bc abXdef") = refl
```

수정한 뒤에도 클로저가 읽는 값은 `bc`입니다. `slice`는 원본과 저장 공간을
공유할 수 있습니다. `store`는 새 값을 반환합니다. 이전 값을 참조할 곳이
하나뿐이면 컴파일러가 그 버퍼를 재사용할 수 있습니다. 작은 조각 하나가
커다란 원본을 계속 살려 둘 수도 있습니다. 현재 구현에서 독립된 복사본이
필요하다면 `joinBytes(cons(view, nil[Bytes]()))`를 쓸 수 있습니다.

## 실행할 때 일어나는 일

- [저장 위치 분석](../compiler/lower_storage.jhl)을 거쳐 가능한 지역 레코드의
  필드와 한 바이트 값, 읽기 전용 조각을 현재 호출의 스택에 둡니다.
  [소유권 분석](../compiler/x64ownership.jhl)으로 일부 꼬리 재귀의 버퍼를
  재사용합니다. x86-64와 ARM64가 이 최적화를 공유합니다.
- 워드 하나만 돌려주는 호출에서는 임시 할당을 한 번에 회수할 수 있습니다.
  이어 붙인 결과의 길이만 필요한 경우가 한 예입니다. 바이트 스트림도
  다음 단계에 넘길 값이 워드 하나라서 출력 후 임시 공간을 회수할 수 있습니다.
- 운영체제에서 실행하는 네 타깃은 [참조 추적](../compiler/heap_trace.jhl)과
  [블록 회수](../compiler/heap_sweep.jhl) 알고리즘을 공유합니다. 할당 블록이
  가득 차고 확장 여유가 소진되면 실행 중인 스레드가 레지스터를 저장하고
  활성 스택을 검사합니다. 도달 가능한 값의 참조를 따라가며 조각의 원본도
  보존합니다. 내부 주소를 별도의 표에 표시합니다. 정렬한 할당 크기가
  248바이트 이하면 크기도 같은 표에 기록합니다. 그보다 크면 한 워드를
  더 씁니다. [경계값 테스트](../tests/fixtures/spans.jhl)는 두 경우를
  함께 다룹니다. 사용이 끝난 메모리 매핑을 통째로 회수하며 사용 중인
  값은 옮기지 않습니다.
- 회수 중에는 실행이 잠시 멈출 수 있습니다. 주소처럼 보이는 숫자 때문에
  메모리가 남거나 값 하나 때문에 블록 전체가 유지될 수 있습니다. 큰 데이터,
  깊은 호출, 긴 계산으로 메모리가 소진될 수도 있습니다. 전체 메모리나
  실행 시간의 고정 상한을 보장하지 않습니다.
- 보드 이미지와 C 오브젝트에는 운영체제의 할당기가 없습니다. 같은 연산을
  레지스터와 스택으로 처리할 수 있어야 합니다. 런타임 할당이 필요하면
  컴파일 오류가 납니다. [`verify`](stack.ko.md)로 한 함수를 독립적으로
  검사하고 스택 상한까지 요구할 수 있습니다.

## 실행해 보기

[바이트 조각](../tests/fixtures/lifetime.jhl)을 백만 번의 갱신 뒤에도 읽고
[콜백](../tests/fixtures/turns.jhl)에 보관한 원래 인자와 클로저를 요청 15만 건
뒤에 확인합니다. 저장소 루트에서 실행하세요.

```sh
out/jihoop run tests/fixtures/lifetime.jhl
out/jihoop run tests/fixtures/turns.jhl -- xyz
out/jihoop verify tests/storage-fields.jhl
```

첫 명령은 출력 없이 성공하고 두 번째 명령은 `ok`를 출력합니다.
마지막 명령은 [독립 실행 예제](../tests/storage-fields.jhl)의 힙 할당이
두 아키텍처 모두 0바이트이고 스택 상한이 160바이트라고 알려 줍니다.
