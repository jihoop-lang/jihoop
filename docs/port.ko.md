# 순수 `.jhp` 패키지를 `.jhl`로 옮기기

[English](port.md) · [파일 모듈](modules.ko.md) · [원본 `.jhp` 검사](pure.ko.md) · [컬렉션](../lib/data/README.ko.md)

`out/jihoop port`는 순수 `.jhp` 진입 파일과 그 파일이 가져오는 모듈을
편집 가능한 `.jhl` 파일로 만듭니다. 완성된 디렉터리를 옮겨도 원본 소스
없이 새 프로그램에서 가져와 쓸 수 있습니다.

## 첫 예제 변환하기

[`out/jihoop`](../README.ko.md)을 준비한 뒤 저장소 최상위 디렉터리에서
실행하세요. [패널 예제](../examples/higher.jhp)는 저장소 안의 파일만으로
실행할 수 있습니다. `port`에 새 출력 디렉터리를 지정하세요.

```sh
out/jihoop port -o out/panel examples/higher.jhp
out/jihoop prove out/panel/higher.jhl
out/jihoop run out/panel/higher.jhl
```

변환한 프로그램은 `same label`을 출력합니다. 증명에서는 `Panel`에 있는
정사각형의 네 변을 모두 검사합니다. 변환한 코드를 다른 버전과 비교하려면
다음 실행 때 새 디렉터리를 지정하세요.

## 외부 모듈의 체 변환하기

이후 예제에서는 `../libmath`에 [libmath의 830b61f 버전](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)이
있다고 가정합니다. 모든 명령은 오프라인으로 실행할 수 있습니다.
[libmath의 `.jhl` 버전](https://github.com/jihoop-lang/libmath/tree/075edcfde4bb088f6ef391716b6607e5e7513fc8)이
이미 있다면 그 안의 모듈을 바로 가져와 쓸 수 있습니다.

```sh
out/jihoop port --package libmath ../libmath -o out/switches ../libmath/examples/switches.jhp
out/jihoop run out/switches/libmath/examples/switches.jhl
```

마지막 명령은 `false true false`를 출력합니다.
`out/switches/libmath/examples/switches.jhl`을 열어 보세요.
이제 두 원소 체의 연산과 증명을 `../algebra/f2.jhl`에서 가져옵니다.
소거 법칙 증명의 마지막 단계에서는 가져온 `xorZero`를 씁니다.

[홀짝 판별 예제](../examples/parity.jhl)는 옮겨 온 체를 쓰는 `.jhl`
프로그램입니다. 표준 입력에 있는 `1`의 개수가 홀수인지 짝수인지 알려 줍니다.

```sh
printf 1011 | out/jihoop run --package math out/switches/libmath examples/parity.jhl
printf 1001 | out/jihoop run --package math out/switches/libmath examples/parity.jhl
```

두 결과는 각각 `odd`와 `even`입니다. 예제의 `sample` 정리에서 예상 결과를
바꾼 뒤 같은 패키지 경로로 `out/jihoop check`를 실행해 보세요.
프로그램을 빌드하기 전에 검사기가 잘못된 증명을 찾아냅니다.

## 여러 모듈을 함께 옮기기

```sh
out/jihoop port -o out/math --package libmath ../libmath \
  ../libmath/mod.jhp ../libmath/examples/switches.jhp \
  examples/libmath-fold.jhp examples/libmath-circle.jhp
out/jihoop prove out/math/libmath/mod.jhl
out/jihoop run out/math/libmath-fold.jhl
out/jihoop run out/math/libmath-circle.jhl
```

여러 파일이 공유하는 모듈은 한 번만 만듭니다. `prove`는 [원본 소스](pure.ko.md#지원-범위)와
같이 파일 174개에서 정리 403개를 확인합니다. 마지막 두 프로그램은 각각
`six`와 `false true false`를 출력합니다. `mod.jhp`는 libmath의 기초 분야를
가져옵니다. 여기에 포함되지 않은 전문 분야는 진입 파일을 추가로 지정하세요.
지정한 파일과 그 파일들이 가져오는 모듈을 변환합니다.

* 이미 있는 디렉터리 아래에 **새 경로**를 지정하세요. 변환을 모두 마친 뒤
  디렉터리 이름을 한 번에 바꿔 결과를 공개합니다. 같은 이름의 파일이나
  디렉터리가 있으면 덮어쓰지 않고 중단합니다.
* `--package NAME DIR`로 지정한 소스는 `NAME/` 아래에 놓습니다. 경로가
  겹치면 가장 구체적인 경로를 따릅니다. 나머지 파일은 공통 상위 디렉터리를
  기준으로 위치를 유지합니다. 별개 프로젝트를 구분할 때 패키지 이름을
  지정하면 편리합니다. 가져오기 경로는 모두 상대 경로가 되며 `.jhl`로 끝납니다.
* Jihoop은 변환한 진입 파일의 경로를 입력 순서대로 한 번씩 출력합니다.
  패키지 설정, 라이선스 등은 복사하지 않습니다. 재배포할 때는 해당 소스의
  라이선스와 고지 사항을 함께 제공하세요.
* 컴파일러는 원본을 검사하고 이름을 해석한 선언을 코드로 출력합니다.
  생성한 프로젝트를 패키지 매핑 없이 다시 읽어 검사합니다. 누락된 모듈,
  잘못된 증명, 지원하지 않는 문법을 만나면 중단합니다. 두 번째 검사는
  출력 코드의 타입 오류를 잡아냅니다. 동작을 확인하려면 라이브러리 자체의
  예제와 테스트도 실행하세요.

## libmath 전체 옮기기

위에서 사용한 libmath v0.2.2에는 `mod.jhp`의 의존성에 포함되지 않는
위상수학, 대수학 등의 전문 분야까지 순수 라이브러리 모듈 1,646개가 있습니다.
아래 Bash 예제는 이 버전의 디렉터리 구조에 맞게 모듈을 골라 실행 예제
5개와 함께 옮깁니다. Jihoop 저장소 최상위 디렉터리에서 같은 Bash 세션을
사용하세요. 전체 변환에는 수 GiB의 메모리가 필요합니다. 명령줄 길이 제한에
걸리면 필요한 진입 파일을 작은 묶음으로 나누어 변환하세요.

```bash
modules=()
for src in ../libmath/*.jhp ../libmath/*/*.jhp; do
  case ${src#../libmath/} in
    build.jhp|ci.jhp|project.jhp|examples/*|scripts/*|site/*|testing/*|tests/*) continue ;;
  esac
  modules+=("$src")
done
programs=(../libmath/examples/switches.jhp examples/libmath-{grove,fold,circle,sheets}.jhp)
printf '%s library modules\n' "${#modules[@]}"
out/jihoop port -o out/math-all --package libmath ../libmath \
  "${modules[@]}" "${programs[@]}" > out/math-all.paths
out/jihoop check out/math-all/libmath/topology/deckorbit.jhl
out/jihoop check out/math-all/libmath/twist/actionlinear.jhl
printf 1011 | out/jihoop run --package math out/math-all/libmath examples/parity.jhl
```

총 1,651개 소스 파일이 생성됩니다. 마지막 명령은 `odd`를 출력합니다.
변환한 진입 파일의 경로는 `out/math-all.paths`에 기록합니다. 셸의 출력
리디렉션은 기존 목록을 덮어쓰므로 보관할 목록이 있다면 다른 이름을 쓰세요.

### 옮긴 모듈로 다수결 프로그램 실행하기

[다수결 예제](../examples/vote.jhl)는 같은 길이의 비트열 세 개를 받아 각
자리에서 두 개 이상 일치하는 값을 고릅니다. 다음 명령은 `1010`을 출력합니다.

```sh
out/jihoop run --package math out/math-all/libmath examples/vote.jhl -- 1011 1110 0010
```

비트를 F₂의 원소로 보면 다수결의 결과는 `ab + ac + bc`입니다. 예제에서는
이를 `ab + (a + b)c`로 계산합니다. `firstTwo`, `outsideTwo`, `lastTwo`는
같은 비트 두 개가 어느 자리에 오더라도 그 비트가 선택됨을 증명합니다.
세 증명에서 [환 전술](ring.ko.md)이 `a² = a`와 `x + x = 0`을 사용합니다.
두 입력이 같은 자리에서 모두 틀리면 원래 비트를 복원할 수 없습니다.

## 라이브러리를 쓰는 증명까지 옮기기

앞에서 만든 `modules`와 `programs` 배열을 그대로 사용합니다. 증명 파일까지
한꺼번에 옮길 계획이라면 앞 예제의 변환 명령은 생략해도 됩니다.
아래에서는 `libmath/tests/` 바로 아래에 있는 증명 파일 321개를 추가합니다.
빌드·테스트 도구, `fn main`이 있는 실행 프로그램 19개와 의도적으로 잘못
작성한 `*_bad.jhp` 13개는 제외합니다.

```bash
proofs=()
for src in ../libmath/tests/*.jhp; do
  case ${src##*/} in
    *_bad.jhp|main.jhp|optional.jhp|project.jhp) continue ;;
  esac
  if grep -q '^fn main(' "$src"; then continue; fi
  proofs+=("$src")
done
printf '%s proof files\n' "${#proofs[@]}"
out/jihoop port -o out/math-tests --package libmath ../libmath \
  "${modules[@]}" "${proofs[@]}" "${programs[@]}" > out/math-tests.paths
out/jihoop check out/math-tests/libmath/tests/ring_tactic.jhl
out/jihoop check out/math-tests/libmath/tests/intremainders.jhl
```

실행 예제 5개를 포함해 총 1,972개 소스 파일이 생성됩니다. `ring_tactic.jhl`은
[환 전술](ring.ko.md)로 서로 다른 항 64개의 합과 곱에서 두 묶음의 순서를
바꿔도 값이 같음을 증명합니다. 라이브러리와 증명 파일 1,967개를 한꺼번에
검사하려면 `--` 뒤에 파일을 모두 지정하세요. 두 번째 명령은 원본 소스나
패키지 경로 설정 없이 변환한 소스만 검사합니다.

```bash
out/jihoop check --package libmath ../libmath -- "${modules[@]}" "${proofs[@]}"
converted=()
for src in "${modules[@]}" "${proofs[@]}"; do
  converted+=("out/math-tests/libmath/${src#../libmath/}")
done
out/jihoop check -- "${converted[@]/%.jhp/.jhl}"
```

의도적으로 잘못 작성한 파일은 하나씩 검사하세요. 한 증명에서 멈추면 다른
증명은 검사할 수 없기 때문입니다. 아래 명령은 `algebra_bad.jhp`에서
`refl endpoints differ`를 보고하고 상태 1로 종료해야 합니다. 모듈이 없거나
검사 한도에 도달했다면 다른 문제입니다.

```sh
out/jihoop check --package libmath ../libmath ../libmath/tests/algebra_bad.jhp
```

## 생성된 코드 읽기

| 중괄호 문법의 `.jhp` | 생성된 `.jhl` | 의미 |
| --- | --- | --- |
| `theorem` | `lemma` | 등가성 검사 중 증명을 펼칠 수 있습니다. `.jhl`의 `theorem`은 불투명합니다. |
| `Type3`, `Type17` | `Type(3)`, `Type(17)` | 우주 준위를 명시합니다. |
| `.{u}` | `.{u = 0}` | 호출 시 결정되지 않는 준위에 0을 씁니다. |
| `def flip(on)` | `def flip(on: _)` | 매개변수 타입을 추론합니다. |
| `Equiv`, `Glue`, `glue`, `unglue` | `BiEquiv`, `BiGlue`, `biGlue`, `biUnglue` | 좌역과 우역의 증명을 따로 유지합니다. |
| 라이브러리의 `List`, `nil`, `List_` | `List_`, `nil_`, `List__` | 기본 이름 및 이미 바꾼 이름과의 충돌을 피합니다. |
| 순수 스크립트의 마지막 `println` | `main` 안의 `renderLine` | 줄바꿈이 붙은 바이트열을 반환합니다. |

생성한 지역 이름에는 `jhl_` 접두사를 씁니다. 선언의 공개 범위와 가능한 한
많은 주석을 유지합니다. 공백과 주석의 위치는 달라질 수 있습니다.
`port`는 [지원하는 순수 문법](pure.ko.md)으로 쓴 `.jhp` 파일을 경로로
입력받습니다. 두 문법을 섞은 프로젝트는 `out/jihoop check`나 `out/jihoop run`으로
처리하세요. 명령형 `fn` 선언, 가변 상태, 외부 함수 호출과 일반 입출력은
직접 다시 설계해야 합니다.
