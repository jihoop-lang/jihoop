# 첫 프로그램과 증명

신호등의 색을 세 번 바꾸면 처음 색으로 돌아올까요? 먼저 한 번 바꿔 보고,
어떤 색에서 출발해도 규칙이 성립하는지 증명해 봅시다. 마지막으로 증명에
사용한 함수를 그대로 프로그램에서 실행합니다.

웹에서는 코드를 고치고 **실행** 또는 **검사**를 누르세요. 컴파일러가
브라우저 안에서 동작합니다. Ctrl+Enter나 Cmd+Enter를 눌러도 됩니다.
초기화 버튼을 누르면 원래 코드로 돌아갑니다. 각 예제는 파일 하나로
완결됩니다.

## 신호등 바꾸기

빨간불 다음에는 어떤 색이 나올까요? 예제를 실행해 보고 마지막 줄의
`tick(Red)`를 `tick(Amber)`로 바꿔 보세요.

```jihoop run
import "@std/io.jhp" { println }

type Light = Red | Green | Amber

def tick(x: Light) -> Light {
    match x { Red => Green, Green => Amber, Amber => Red }
}

fn name(x: Light) -> *u8 {
    match x { Red => "red", Green => "green", Amber => "amber" }
}

fn main() { println(name(tick(Red))) }
```

처음에는 `green`이, 바꾼 뒤에는 `red`가 출력됩니다.
`Light` 타입에는 신호등이 가질 수 있는 값이 모두 나열되어 있습니다.
두 `match` 식 모두 세 경우를 빠짐없이 다룹니다. 출력은 `fn`으로 선언한
함수가 맡습니다. `tick`은 증명을 검사하는 도중에도 계산할 수 있게
`def`로 선언했습니다.

## 모든 출발 색에서 확인하기

`Red`에서 시작해 `tick`을 세 번 적용하면 한 바퀴를 돕니다.

여기서는 빨간불에서 출발했습니다. 우리가 확인할 규칙은 모든 출발 색 $x$에
대해 성립해야 합니다.

$$
\forall x : \mathrm{Light},\qquad
\operatorname{tick}^{3}(x) = x
$$

jihoop에서 `Path(Light, a, b)`는 두 색 `a`와 `b`가 같다는 명제입니다.
아래 경로의 한쪽 끝은 `tick`을 세 번 적용한 값이고 반대쪽 끝은 처음 색입니다.

```jihoop check
type Light = Red | Green | Amber

def tick(x: Light) -> Light {
    match x { Red => Green, Green => Amber, Amber => Red }
}

theorem threeTicks : (x: Light) ->
    Path(Light, tick(tick(tick(x))), x) by {
    intro x
    cases x
    refl
}
```

**검사**를 눌러 보세요. 이 파일에는 `main`이 없습니다. 컴파일러는
프로그램을 실행하지 않고도 정리를 검사합니다.

- `intro x`로 처음 색에 이름을 붙입니다.
- `cases x`로 빨강, 초록, 주황 각각에 대해 나머지 단계를 검사합니다.
- `refl`은 양 끝을 계산한 결과가 같을 때 성공합니다.

`Amber => Red`를 `Amber => Green`으로 바꿔 보세요. 빨강에서 출발하면
초록, 주황을 거쳐 다시 초록이 됩니다. 이제 컴파일러가 증명을 거절합니다.
코드를 초기화하고 `refl`만 지우면 아직 증명하지 않은 목표를 볼 수 있습니다.

## 증명한 함수 실행하기

입력의 경우가 유한하고 적을 때는 `decide`로 전부 확인할 수 있습니다.
이번에는 정리와 프로그램이 같은 `tick`을 사용합니다.

```jihoop run
import "@std/io.jhp" { print, println }

type Light = Red | Green | Amber

def tick(x: Light) -> Light {
    match x { Red => Green, Green => Amber, Amber => Red }
}

theorem threeTicks : (x: Light) ->
    Path(Light, tick(tick(tick(x))), x) by { decide }

fn name(x: Light) -> *u8 {
    match x { Red => "red", Green => "green", Amber => "amber" }
}

fn main() {
    var x = Red
    print(name(x))
    var n = 0
    while n < 3 {
        x = tick(x)
        print(" -> ")
        print(name(x))
        n += 1
    }
    println("")
}
```

`red -> green -> amber -> red`가 출력됩니다. `x`의 초깃값을 바꾸고
처음과 마지막 색을 비교해 보세요. 반복 횟수를 두 번으로 줄여도 컴파일은
성공합니다. 정리가 보장하는 것은 `tick`을 **세 번** 호출한 결과입니다.
실제 반복문이 몇 번 호출할지는 이 정리의 범위 밖입니다.

## 내 컴퓨터에서 실행하기

[리눅스 설치 프로그램](https://jihoop-lang.github.io/jihoop/#install)이나
[macOS와 Windows 빌드](targets.md#macos와-windows)로 jihoop을 설치하고
마지막 예제를 빈 디렉터리에 `light.jhp`라는 이름으로 저장하세요.

```sh
jihoop check light.jhp
jihoop run light.jhp
jihoop build light.jhp -o light
./light
```

첫 명령은 소스를 검사하고 두 번째 명령은 컴파일과 실행을 한 번에
처리합니다. 마지막 두 명령은 리눅스나 macOS에서 실행 파일을 만든 뒤 실행합니다.
Windows에서는 PowerShell에서 `jihoop build light.jhp -o light.exe`와
`.\light.exe`를 차례로 실행하세요.
[한국어 문서 경로를 설정](README.md)하면 `jihoop doc start`로
이 글을 오프라인에서도 읽을 수 있습니다.

## 다음에 읽을 글

- [언어 가이드](language.md)에서 함수, 패턴, 메모리 사용법을 익혀 보세요.
- [증명 전술](tactics.md)에서 목표를 한 단계씩 풀어 보세요.
- [타입 사이의 경로](cubical.md)에서 증명이 어떻게 계산을 담는지 살펴보세요.
- [신호등 예제](../../examples/tactics.jhp)에서는 `decide`로 세 번의 전이를 한꺼번에 검사합니다.
