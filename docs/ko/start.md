# 첫 프로그램과 증명

첫 줄을 실행하면 뭐가 나올까요? 웹에서는 **실행**을 누르거나
Ctrl+Enter 또는 Cmd+Enter를 누르세요. 코드가 브라우저 안에서 실행됩니다.

```jihoop run
println(6 * 7)
```

`42`가 나오면 `*`를 `+`로 바꿔서 다시 실행해 보세요.
`println`은 괄호 안의 값을 계산해서 한 줄로 보여 줍니다.
예제마다 코드를 따로 고칠 수 있고 초기화 버튼으로 되돌릴 수 있어요.

## 신호등 바꾸기

빨간불 다음에는 어떤 색이 올까요? 코드를 실행한 뒤 마지막 줄의
`tick(Red)`를 `tick(Amber)`로 바꿔 보세요.

```jihoop run
type Light = Red | Green | Amber

def tick(x) = match x {
    Red => Green,
    Green => Amber,
    Amber => Red
}

println(tick(Red))
```

처음에는 `Green`, 바꾼 뒤에는 `Red`가 나옵니다.

- `type Light`는 신호등에 올 수 있는 색을 세 가지로 한정합니다.
- `tick`은 색 하나를 받아 다음 색을 돌려줍니다. `match`에서
  입력과 일치하는 줄을 찾아 화살표 오른쪽의 값을 고릅니다.
- 세 가지 색을 보고 컴파일러가 `x`의 타입이 `Light`임을 알아냅니다.
  `def tick(x: Light)`처럼 입력 타입을 직접 써도 됩니다.
- `def`로 정의한 `tick`은 증명을 검사하는 동안에도 계산할 수 있습니다.

## 모든 출발 색에서 확인하기

빨강에서 출발하면 초록, 주황을 거쳐 다시 빨강입니다.
어떤 색 $x$에서 출발해도 세 번 뒤에 같은 색으로 돌아올까요?

$$
\forall x : \mathrm{Light},\qquad
\operatorname{tick}^{3}(x) = x
$$

정리에서 `a == b`는 두 값이 같다는 뜻입니다. 아래 정리의 왼쪽은
`tick`을 세 번 적용한 결과이고 오른쪽은 처음 색입니다.
**검사**를 누르면 `by decide`가 출발 색 세 가지를 모두 확인합니다.
커널은 `a == b`를 [다른 증명](cubical.md)에서도 쓸 수 있는 `Path(a, b)`로
받아들입니다.

```jihoop check
type Light = Red | Green | Amber

def tick(x) = match x {
    Red => Green,
    Green => Amber,
    Amber => Red
}

theorem threeTicks(x) -> tick(tick(tick(x))) == x by decide
```

직접 틀려 보면 검사기가 무엇을 하는지 알 수 있어요.

1. `Amber => Red`를 `Amber => Green`으로 바꾸고 검사해 보세요.
   `x : Light = Amber`가 반례입니다. 주황에서 출발하면 세 번 뒤에
   초록이 되죠. 오류 메시지에서 `left = Green, right = Amber`를 찾아보세요.
2. 초기화한 다음 `by decide`를 `by ?`로 바꿔 보세요. `?`는 아직 풀지
   못한 목표를 보여 줍니다. 제안에 따라 `decide`를 써서 완성하세요.

## 증명한 함수 실행하기

이제 같은 파일에서 정리를 검사하고 `tick`을 실행합니다.
`var`는 바꿀 수 있는 값입니다. `0..3`은 0, 1, 2이므로
`for` 안의 두 줄은 세 번 실행됩니다.

```jihoop run
type Light = Red | Green | Amber

def tick(x) = match x {
    Red => Green,
    Green => Amber,
    Amber => Red
}

theorem threeTicks(x) -> tick(tick(tick(x))) == x by decide

var light = Red
print(light)
for i in 0..3 {
    light = tick(light)
    print(" ->", light)
}
println()
```

`Red -> Green -> Amber -> Red`가 나옵니다. `var light = Green`으로
바꿔도 처음과 마지막 색이 같죠. 이번에는 `0..3`을 `0..2`로 줄여 보세요.
색이 달라도 검사는 통과합니다. 정리가 보장하는 것은 `tick`을 세 번
호출한 결과입니다. 실제로 몇 번 호출할지는 반복문이 정합니다.

## 내 컴퓨터에서 실행하기

이 소스 버전을 내려받았다면 [리눅스에서 빌드](bootstrap.md)한 뒤
`out/jihoop learn --ko`로 실습할 수 있습니다. 아래 명령은 `jihoop`이
`PATH`에 있다고 가정합니다. 저장소에서는 `jihoop` 대신 `out/jihoop`을 쓰세요.
[마지막 예제](../../examples/learn/light.jhp)를 빈 디렉터리에 `light.jhp`로 저장하세요.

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
`jihoop doc --ko start`로
이 글을 오프라인에서도 읽을 수 있습니다.

다음 프로젝트로 `jihoop init --checked hello`를 실행한 뒤
`jihoop -C hello ci --offline`으로 확인해 보세요. `hello/src/main.jihoop`을
열면 `main`의 타입에 콘솔 입출력 효과가 보입니다. 각 동작에 필요한 효과만
허용하는 방법은 [효과와 증명](checked.md)에서 다룹니다.

## 다음에 읽을 글

[한국어 실습 화면](https://jihoop-lang.github.io/jihoop/?lang=ko#playground)을
공유하려면 `#playground` 앞에 `?lang=ko`를 넣으세요. 영어는 `?lang=en`을 씁니다.
링크에서 지정한 언어는 이번 방문에만 적용됩니다. 지정하지 않으면 저장한
설정이 우선이고, 저장한 설정이 없으면 브라우저 언어를 따릅니다.

- [입력한 숫자 더하기](https://jihoop-lang.github.io/jihoop/?example=learn/total#playground)에서
  `12`, `14`, `16`을 한 줄에 하나씩 입력하고 실행해 합계를 확인하세요.
  `16` 앞에 빈 줄을 넣으면 어떻게 달라질까요?
- [언어 가이드](language.md)에서 함수, 패턴, 메모리 사용법을 익혀 보세요.
- [증명 전술](tactics.md)에서 목표를 한 단계씩 풀어 보세요.
- [타입 사이의 경로](cubical.md)에서 증명이 어떻게 계산을 담는지 살펴보세요.
- [신호등 예제](../../examples/tactics.jhp)에서는 `decide`로 세 번의 전이를 한꺼번에 검사합니다.
