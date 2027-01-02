# 컴파일러, 검증, 실행 성능

## 편집기 요청, 분기 실행과 안전성 검사

### 표준 라이브러리의 공개 이름 찾기

`jihoop doc`은 선언을 읽고 공개 이름을 한 번에 정렬합니다. 다른 함수의
본문을 작성하는 중에도 함수 선언을 찾아볼 수 있습니다. `jihoop check`는
기존과 같이 코드 전체를 검사합니다.

[측정 프로그램](../../bench/library_docs.jhp)은 같은 `lib/`와 `docs/`를 사용해
요청마다 새 프로세스를 실행합니다. 첫 응답과 이후 응답이 모두 같은지
확인하고, 첫 쌍은 버린 뒤 실행 순서를 번갈아 바꿉니다.
[21쌍의 기록](../../bench/results/checked-programs/library-docs-c66d8866.json)에서
실행 시간의 중앙값과 `c66d8866`이 더 빨랐던 횟수를 구했습니다.
`get`은 같은 이름이 있는 모듈 목록을 보여 줍니다.

| `doc`에 넘긴 이름 | `f9f0e04f` (ms) | `c66d8866` (ms) | 더 빨랐던 횟수 |
| --- | ---: | ---: | ---: |
| `std.number.checked_div` | 162.621 | 37.733 | 21/21 |
| `std.slice` | 249.559 | 46.168 | 21/21 |
| `get` | 130.989 | 31.043 | 20/21 |
| `std` | 145.714 | 33.015 | 21/21 |

2027년 1월 2일 x86-64 Linux에서 두 1단계 컴파일러를 AMD EPYC 9V74의
CPU 2에 고정해 측정했습니다. `c66d8866`에서 아래 명령을 실행하세요.
환경에 따라 CPU 번호를 바꿀 수 있습니다.

```sh
for rev in f9f0e04f c66d8866; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
old=out/perf/f9f0e04f/out/jihoop
new=out/perf/c66d8866/out/jihoop
"$new" build --offline -O3 bench/library_docs.jhp -o out/doc-times
out/doc-times "$old" --current "$new" --cpu 2 --repeats 21 --json out/doc-times.json
```

### 모듈 별칭으로 이름 자동 완성하기

[자동 완성 측정 프로그램](../../bench/completion.jhp)은 LSP 서버를 시작하고
줄 끝이 CRLF인 파일을 연 뒤 한글 식별자 256개에 대해 자동 완성을 요청합니다.
별칭은 공개 이름이 각각 256개인 모듈 두 개를 가리킵니다. 시간 측정이 끝나면
응답마다 이름과 종류, UTF-16 기준 교체 범위를 확인합니다. 첫 번째 접두어와
일치하는 비공개 이름도 하나 있습니다.

`4bea2967`과 [기존 컴파일러](../../bench/results/checked-programs/completion-b0059652-4bea2967.json)를
비교하고 [커서 위치를 재사용하기 직전 버전](../../bench/results/checked-programs/completion-4aa74e7f-4bea2967.json)과도
별도로 비교했습니다. 각 화살표는 변경 전후의 세션 시간 중앙값을 밀리초로
표시합니다. 그 옆에는 `4bea2967`이 더 빨리 끝난 쌍의 수를 적었습니다.

| 별칭 수 | `b0059652`에서 변경 | 단축된 쌍 | `4aa74e7f`에서 변경 | 단축된 쌍 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 26.033 → 15.962 | 21/21 | 28.964 → 18.507 | 19/21 |
| 8 | 43.975 → 21.340 | 21/21 | 24.213 → 17.201 | 20/21 |
| 128 | 218.821 → 20.928 | 21/21 | 34.766 → 23.571 | 21/21 |

[공개 이름 목록을 공유](../../bench/results/checked-programs/completion-d3a3e4ef.json)한
효과는 같은 모듈을 가리키는 별칭이 많을 때 가장 컸습니다. 줄 시작 위치는
별칭이 하나일 때도 재사용할 수 있습니다. 서버는 문서 1KiB당 최대 한 곳에서
커서 상태를 기억하고 내용이 바뀌면 기록을 지웁니다. 측정 중에는 파일을
열어 둔 채 수정 없이 256번 요청했습니다.

2027년 1월 2일 x86-64 Linux에서 두 1단계 컴파일러를 AMD EPYC 9V74의
CPU 2에 고정했습니다. 한 쌍으로 예열한 뒤 실행 순서를 번갈아 바꿔 21쌍을
측정했습니다. `4bea2967`에서 재현하려면 사용 가능한 CPU 번호를 고르세요.

```sh
for rev in b0059652 4aa74e7f 4bea2967; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
tested=out/perf/4bea2967/out/jihoop
"$tested" build --offline bench/completion.jhp -o out/completion
for prev in b0059652 4aa74e7f; do
  out/completion "out/perf/$prev/out/jihoop" --current "$tested" \
    --cpu 2 --repeats 21 --json "out/completion-$prev-4bea2967.json"
done
```

### 바뀌지 않은 모듈 다시 검사하기

[반복 검사 측정 프로그램](../../bench/rechecks.jhp)은 세션마다 새 프로세스를
실행합니다. 처음 한 번 검사하고 표준 입력으로 16번 더 검사를 요청합니다.
프로세스 시작부터 종료까지 걸린 시간을 재고, 응답마다 검사한 모듈 수와
재사용한 모듈 수를 확인합니다.

표에는 시간의 중앙값과 새 버전이 더 빨랐던 횟수를 적었습니다. 두 번 모두
`47fefc52`와 `eede8361`을 비교했습니다. 새 버전은 소스를 여러 바이트씩
비교하고, 가져오는 모듈이 많으면 경로와 파일 식별 정보로 색인을 만듭니다.

| 세션 | [첫 측정](../../bench/results/checked-programs/rechecks-eede8361-21.json) (ms) | 단축된 쌍 | [재측정](../../bench/results/checked-programs/rechecks-eede8361-51.json) (ms) | 단축된 쌍 |
| --- | ---: | ---: | ---: | ---: |
| 작은 모듈 두 개 | 1.338 → 1.528 | 6/21 | 1.422 → 1.424 | 24/51 |
| 같은 코드에 주석 2MiB 추가 | 132.087 → 51.477 | 20/21 | 143.431 → 53.275 | 50/51 |
| 파일 300개를 가져오는 진입점 | 196.820 → 64.974 | 20/21 | 224.506 → 63.813 | 51/51 |

작은 모듈 두 개는 첫 측정에서 느려졌고 재측정에서는 차이가 거의 없었습니다.
큰 입력 두 종류는 두 번 모두 빨라졌습니다. 파일을 수정하면 재사용할 수 있는
모듈 수가 달라지므로 이 표는 파일이 그대로일 때만 적용됩니다.

### 컴파일러 소스 검사하기

[단일 검사 측정 프로그램](../../bench/names.jhp)은 매번 새 프로세스로
`check --offline`을 실행합니다. 두 컴파일러에 같은 `b0059652` 버전의
`compiler/main.jhp`와 표준 라이브러리를 사용했습니다.

| `b0059652`와 비교한 버전 | 시간 중앙값 (ms) | 단축된 쌍 |
| --- | ---: | ---: |
| [`c66d8866`](../../bench/results/checked-programs/compiler-c66d8866.json) | 3418.469 → 3056.670 | 13/21 |
| [`a121b127`](../../bench/results/checked-programs/compiler-a121b127.json) | 3584.823 → 3629.561 | 13/31 |

`a121b127`의 중앙값은 기준 버전보다 1.2% 높았습니다.
기준 버전의 시간도 측정마다 달라지므로 같은 행 안에서 비교하세요.
두 측정 프로그램 모두 2027년 1월 2일 x86-64 Linux에서 1단계 컴파일러를
AMD EPYC 9V74의 CPU 2에 고정했습니다. 한 쌍으로 예열하고 실행 순서를
번갈아 바꿨습니다. `a121b127`에서 실행할 때 환경에 맞게 CPU 번호를 바꾸세요.

```sh
for rev in b0059652 47fefc52 eede8361 c66d8866 a121b127; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
current=out/perf/eede8361/out/jihoop
"$current" build --offline -O3 bench/rechecks.jhp -o out/recheck-bench
for n in 21 51; do
  out/recheck-bench out/perf/47fefc52/out/jihoop --current "$current" \
    --cpu 2 --repeats "$n" --json "out/rechecks-$n.json"
done
base=out/perf/b0059652
for rev in c66d8866 a121b127; do
  n=21
  if [ "$rev" = a121b127 ]; then n=31; fi
  out/perf/$rev/out/jihoop build --offline -O3 bench/names.jhp -o out/checks
  JIHOOP_LIB="$PWD/$base/lib" out/checks "$base/out/jihoop" \
    --current "out/perf/$rev/out/jihoop" --cpu 2 --repeats "$n" \
    --source "$base/compiler/main.jhp" --json "out/checks-$rev.json"
done
```

### `4030b9d1`에서의 컴파일러와 편집기 성능

2027년 1월 2일 x86-64 Linux에서 두 1단계 컴파일러를 AMD EPYC 9V74의
CPU 2에 고정했습니다. 한 쌍을 예열에 쓴 뒤 어느 쪽을 먼저 실행할지 번갈아
바꿨습니다. 표에는 각 버전의 중앙값과 같은 쌍에서 `4030b9d1`이 더 빨리
끝난 횟수를 실었습니다.

[컴파일러 검사](../../bench/results/checked-programs/compiler-4030b9d1.json)는
같은 `f7860135` 소스와 표준 라이브러리를 대상으로 `check --offline`
프로세스 전체 시간을 잰 결과입니다. [편집기 측정](../../bench/results/checked-programs/editor-4030b9d1.json)에는
서버 시작, 파일 열기, 요청 처리와 응답 읽기가 포함됩니다.
정의로 이동하는 각 항목에서는 응답 1,024개를 확인합니다.

| 입력 | 측정 쌍 | `f7860135` (ms) | `4030b9d1` (ms) | 시간이 줄어든 쌍 |
| --- | ---: | ---: | ---: | ---: |
| 컴파일러 소스 | 11 | 5,700.190 | 2,611.031 | 11/11 |
| 편집 1건 | 7 | 25.022 | 25.080 | 5/7 |
| 편집 257건 일괄 적용 | 7 | 44.345 | 25.198 | 7/7 |
| 편집 2,049건 일괄 적용 | 7 | 1,287.587 | 53.710 | 7/7 |
| 편집 12,001건 일괄 적용 | 7 | 33,379.716 | 152.705 | 7/7 |
| 정의로 이동, 사용처 64곳 | 7 | 27.440 | 26.210 | 4/7 |
| 정의로 이동, 사용처 65,536곳 | 7 | 693.150 | 288.157 | 7/7 |
| 정의로 이동, 한 줄에 사용처 8,192곳 | 7 | 813.756 | 76.067 | 7/7 |

편집 1건은 양쪽 모두 약 25ms가 걸렸습니다. 편집 12,001건은 CRLF 줄바꿈을
쓰는 파일에서 한글 식별자 하나가 등장하는 모든 위치를 요청 하나로 바꾸는
경우입니다. 한 번에 바꾸는 위치 수에 따라 효과가 달라집니다.

재현하려면 `4030b9d1`에서 아래 명령을 실행하세요. CPU 번호는 실행 환경에
맞게 바꾸세요.

```sh
for rev in f7860135 4030b9d1; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
old=out/perf/f7860135/out/jihoop
tested=out/perf/4030b9d1/out/jihoop
"$tested" build --offline bench/editor.jhp -o out/editor-current
"$tested" build --offline bench/names.jhp -o out/check-current
out/editor-current "$old" --current "$tested" --cpu 2 --repeats 7 \
  --json out/editor-4030b9d1.json
JIHOOP_LIB="$PWD/out/perf/f7860135/lib" out/check-current "$old" --current "$tested" \
  --cpu 2 --repeats 11 --source out/perf/f7860135/compiler/main.jhp --json out/compiler-4030b9d1.json
```

### 이전 측정

**컴파일러 자체를 검사할 때**는 원본 `f7860135`의 컴파일러 소스와 표준
라이브러리를 두 빌드에 똑같이 사용했습니다. `check --offline`의
[9회 측정 중앙값](../../bench/results/checked-programs/compiler-cpu2.json)은
`f7860135`에서 6.378초, 수명 검사도 개선한 `2f5000ba`에서 4.243초였습니다.
이 작업은 실행 파일을 생성하지 않습니다.

2027년 1월 1~2일에 x86-64 Linux에서 AMD EPYC 9V74의 CPU 2에 프로세스를
고정했습니다. 1단계 컴파일러 두 개로 한 번씩 예열한 뒤 실행 순서를 번갈아
바꿨습니다. 표는 입력별 전체 프로세스 실행 시간의 중앙값이며 링크에서
모든 측정값을 확인할 수 있습니다. 편집기 시간에는 서버 시작, 파일 검사,
메시지 교환과 응답 읽기가 포함됩니다.

| 입력 | 횟수 | `f7860135` (ms) | `627c50a0` (ms) |
| --- | ---: | ---: | ---: |
| [한 번에 257곳 편집](../../bench/results/checked-programs/editor-cpu2.json) | 7 | 48.805 | 30.466 |
| [한 번에 12,001곳 편집](../../bench/results/checked-programs/editor-cpu2.json) | 7 | 37,699.153 | 212.493 |
| [정의로 이동, 사용 위치 64곳](../../bench/results/checked-programs/editor-cpu2.json) | 7 | 35.142 | 41.688 |
| [정의로 이동, 사용 위치 65,536곳](../../bench/results/checked-programs/editor-cpu2.json) | 7 | 765.809 | 385.254 |
| [정의로 이동, 한 줄에 사용 위치 8,192곳](../../bench/results/checked-programs/editor-cpu2.json) | 7 | 993.977 | 80.508 |
| [연속된 정수 키 16개의 `match`](../../bench/results/checked-programs/match-cpu2.json) | 9 | 7.531 | 3.040 |
| [연속된 정수 키 1,024개의 `match`](../../bench/results/checked-programs/match-cpu2.json) | 9 | 537.302 | 3.597 |
| [분기 합류 지점 700개 검사](../../bench/results/checked-programs/range-cpu2.json) | 9 | 102.299 | 14.975 |

[편집기 벤치마크](../../bench/editor.jhp)는 한글 식별자와 CRLF 줄바꿈이 있는
파일에서 이름 변경에 필요한 편집을 한꺼번에 적용합니다. 정의로 이동할 때는
입력마다 응답 1,024개를 확인합니다. 가장 작은 파일에서 정의를 찾는 시간은
늘었습니다. [분기 실행 벤치마크](../../bench/match.jhp)는 일치하지 않는 키도
포함해 총 1,048,576번 조회하고 결과의 합을 확인합니다. 키가 1,024개일 때
`-O3` 실행 파일이 20,838바이트에서 1,844바이트로 줄었습니다.
실행 시간에 컴파일 시간은 포함하지 않았습니다.

길이 확인, 원소 읽기와 쓰기를 300번 반복하는 프로그램도
[별도로 9회 검사](../../bench/results/checked-programs/reads-cpu2.json)했습니다.
검사 시간은 `627c50a0`에서 96.956ms, `fba3dee2`에서 14.957ms였습니다.
쓰기가 일어나면 이전에 읽은 길이를 다시 쓸 수 없으므로 그 값을
이후의 모든 분기까지 추적할 필요가 없습니다.

[JSON 조회](../../bench/json.jhp)는 `627c50a0` 한 빌드에서 두 API를 비교했습니다.
두 방법 모두 레코드 8,192개를 순서를 섞어 읽습니다. 큰 배열 하나를
`json.at`으로 반복 조회하면 131.510ms, `json.collect`로 한 번 색인을
만들어 조회하면 0.900ms가 걸렸습니다. 원소 8개짜리 배열 1,024개에서는
반복 조회가 0.212ms로 색인을 만드는 0.264ms보다 빨랐습니다.
[7회 측정한 중앙값](../../bench/results/checked-programs/json-cpu2.txt)에는
색인 할당이 포함되며 디코딩은 제외했습니다.

### 제네릭 타입과 편집기 변경 후 재측정

같은 CPU에서 `f7860135`를 기준으로 다시 측정했습니다.
[스키마 생성기](../../bench/specializations.jhp)는 서로 다른 열 타입
4,096개를 만들고 타입마다 특수화를 두 번 요청합니다. 양쪽 컴파일러로
빌드한 프로그램 모두 `16781312`를 출력했습니다. 시간은 검사 단계만 쟀습니다.

| 입력 | 횟수 | `f7860135` (ms) | `5ea31054` (ms) |
| --- | ---: | ---: | ---: |
| [`f7860135`의 컴파일러 소스](../../bench/results/checked-programs/compiler-5ea31054.json) | 9 | 6,124.948 | 3,952.850 |
| [열 타입 4,096개](../../bench/results/checked-programs/schema-5ea31054.json) | 9 | 1,433.335 | 354.051 |
| [편집 12,001건 일괄 적용](../../bench/results/checked-programs/editor-5ea31054.json) | 7 | 36,280.087 | 175.947 |
| [정의로 이동, 사용처 64곳](../../bench/results/checked-programs/editor-5ea31054.json) | 7 | 29.758 | 32.116 |
| [정의로 이동, 사용처 65,536곳](../../bench/results/checked-programs/editor-5ea31054.json) | 7 | 671.787 | 328.575 |
| [정의로 이동, 한 줄에 사용처 8,192곳](../../bench/results/checked-programs/editor-5ea31054.json) | 7 | 902.664 | 92.984 |

정의로 이동하는 각 항목은 요청을 1,024번 보냅니다. 이번에도 가장 작은
파일에서는 시간이 더 걸렸습니다. 실행 시점에 따라 기준값도 달라지므로
같은 행의 두 값을 비교하세요.

재현하려면 `5ea31054`의 벤치마크 소스를 사용하고 프로세스가 쓸 수 있는
CPU 번호를 지정하세요. 편집기 명령에 `--quick`을 넣으면 큰 파일을 건너뜁니다.

```sh
for rev in f7860135 627c50a0 fba3dee2 2f5000ba 5ea31054; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
old=out/perf/f7860135/out/jihoop
mid=out/perf/627c50a0/out/jihoop
new=out/perf/fba3dee2/out/jihoop
indexed=out/perf/2f5000ba/out/jihoop
"$indexed" build --offline bench/names.jhp -o out/bench-check
JIHOOP_LIB="$PWD/out/perf/f7860135/lib" out/bench-check "$old" --current "$indexed" \
  --cpu 2 --repeats 9 --source out/perf/f7860135/compiler/main.jhp --json out/compiler.json
"$mid" bench/editor.jhp -- "$old" --current "$mid" --cpu 2 --repeats 7 --json out/editor.json
"$mid" bench/match.jhp -- "$old" --current "$mid" --cpu 2 --repeats 9 --json out/match.json
"$new" run --offline bench/range_joins.jhp -- 700 >out/range-700.jhp
"$new" run --offline bench/range_joins.jhp -- --reads 300 >out/reads-300.jhp
"$mid" bench/names.jhp -- "$old" --current "$mid" --cpu 2 --repeats 9 \
  --source out/range-700.jhp --json out/range.json
"$new" bench/names.jhp -- "$mid" --current "$new" --cpu 2 --repeats 9 \
  --source out/reads-300.jhp --json out/reads.json
"$mid" build --offline -O3 bench/json.jhp -o out/bench-json
taskset -c 2 out/bench-json

late=out/perf/5ea31054/out/jihoop
"$late" build --offline bench/names.jhp -o out/bench-check-column
"$late" run --offline bench/specializations.jhp >out/perf/specializations4096.jhp
JIHOOP_LIB="$PWD/out/perf/f7860135/lib" out/bench-check-column "$old" --current "$late" \
  --cpu 2 --repeats 9 --source out/perf/f7860135/compiler/main.jhp --json out/compiler-late.json
out/bench-check-column "$old" --current "$late" --cpu 2 --repeats 9 \
  --source out/perf/specializations4096.jhp --json out/schema-late.json
"$late" bench/editor.jhp -- "$old" --current "$late" --cpu 2 --repeats 7 --json out/editor-late.json
```

### 함수 호출을 거쳐 범위 전달하기

2027년 1월 2일 같은 CPU에서 `f7860135`의 컴파일러와 라이브러리를
검사했습니다. 호출되는 함수부터 분석하면 그 반환값에 대해 증명한 사실을
호출한 쪽에서 바로 사용할 수 있습니다. [다음에는 역순으로](optimization.md#범위-검사)
분석해 여러 함수를 거쳐 전달되는 인자의 범위도 좁힐 수 있습니다.

분석 순서를 바꾸기 직전과 직후의 1단계 컴파일러로
[15쌍을 측정](../../bench/results/checked-programs/calls-992074ef.tsv)했습니다.
0번 쌍은 예열에만 쓰고 실행 순서를 번갈아 바꿨습니다. 두 행 모두
`check --offline --timings`로 잰 중앙값입니다. 검사 단계 전체에는
범위 분석이 포함되며 프로세스 시작과 종료 시간은 제외했습니다.

| 단계 | `f405eb61` (ms) | `992074ef` (ms) | 시간이 줄어든 쌍 |
| --- | ---: | ---: | ---: |
| 범위 분석 | 1,677.789 | 1,129.013 | 15/15 |
| 검사 단계 전체 | 3,127.550 | 2,642.984 | 14/15 |

별도로 [11쌍의 측정](../../bench/results/checked-programs/compiler-992074ef.json)에서
`f7860135`부터 `992074ef`까지의 모든 변경을 함께 비교했습니다.
같은 입력에 대해 `check --offline` 프로세스 전체 실행 시간의 중앙값은
5,849.924ms에서 2,607.332ms로 줄었습니다.

Linux에서 두 측정을 재현하려면 `992074ef`에서 아래 명령을 실행하세요.
필요하면 CPU 번호를 바꾸세요.

```sh
for rev in f7860135 f405eb61 992074ef; do
  dir=out/perf/$rev
  mkdir -p "$dir"
  git archive "$rev" bootstrap compiler lib proof | tar -xf - -C "$dir"
  (cd "$dir" && ./bootstrap/stage1)
done
checked=out/perf/f7860135/compiler/main.jhp
final=out/perf/992074ef/out/jihoop
"$final" build --offline bench/names.jhp -o out/bench-check-final
(
  export JIHOOP_LIB="$PWD/out/perf/f7860135/lib"
  for pair in $(seq 0 15); do
    order="f405eb61 992074ef"
    if [ $((pair % 2)) -eq 1 ]; then order="992074ef f405eb61"; fi
    for rev in $order; do
      taskset -c 2 "out/perf/$rev/out/jihoop" check --timings --offline "$checked" \
        2>"out/$rev-$pair.log" || exit 1
    done
  done
  out/bench-check-final out/perf/f7860135/out/jihoop --current "$final" \
    --cpu 2 --repeats 11 --source "$checked" --json out/compiler-992074ef.json
)
```

## 텍스트 검색과 JSON 처리

`fd473cae`의 1단계 컴파일러와 벤치마크 소스를 그대로 두고 라이브러리만
바꿔 각각 빌드했습니다. 2027년 1월 2일 x86-64 Linux에서 AMD EPYC 9V74의
CPU 4에 각 프로세스를 고정했습니다. 각 프로세스는 한 번 예열한 뒤 같은
입력 묶음을 텍스트는 11회, JSON은 9회 처리해 시간의 중앙값을 출력합니다.
표는 이 값을 프로세스 15개에서 얻어 다시 중앙값을 구한 결과입니다.
컴파일과 프로세스 시작 시간은 제외했습니다.

[텍스트 벤치마크](../../bench/text.jhp)의 아래 항목은 입력 하나를 한 번씩
훑습니다. [전체 측정값](../../bench/results/checked-programs/text-fd473cae.tsv)에는
짧은 문자열을 반복 검색한 결과도 있습니다. `z`가 없는 로그에서 연속된
`z` 96개를 찾을 때는 96바이트씩 건너뛸 수 있습니다. `a`가 반복되는
입력에서 거의 일치하는 패턴을 찾을 때는 더 많은 비교가 필요합니다.

| 작업 | 바이트 수 | `5a8c543d` (µs) | `fd473cae` (µs) |
| --- | ---: | ---: | ---: |
| CRLF로 끝나는 512줄 순회 | 656,384 | 449.252 | 129.735 |
| `서울` 개수 세기 | 656,384 | 2,862.047 | 1,030.303 |
| `::`로 나누고 각 필드 순회 | 163,840 | 665.567 | 436.473 |
| 입력에 없는 `FAIL` 검색 | 656,384 | 1,157.594 | 218.127 |
| 연속된 `z` 96개 검색 | 656,384 | 1,407.909 | 9.955 |
| 거의 일치하는 패턴 검색 | 524,288 | 1,091.174 | 983.342 |

[JSON 벤치마크](../../bench/json_codec.jhp)의 화살표는 같은 문서 묶음을
`226b7415`와 `7c26943e`에서 처리한 시간을 차례로 보여줍니다. 측정 시간에는
아레나 초기화와 `json.encode`의 두 순회가 포함됩니다. JSON-RPC 항목은
코덱만 측정합니다.
`hover` 인코딩은 [15쌍 중 14쌍](../../bench/results/checked-programs/json-codec-7c26943e.tsv)에서
더 오래 걸렸습니다. `records` 인코딩도 중앙값은 늘었지만 더 느린 경우는
7쌍이었습니다.

| 항목 | 문서당 바이트 수 | 문서 수 | 디코딩 (ms) | 인코딩 (ms) |
| --- | ---: | ---: | ---: | ---: |
| `tiny` | 9 | 49,152 | 14.375 → 12.096 | 5.361 → 5.341 |
| `hover` | 155 | 12,288 | 16.026 → 13.995 | 13.859 → 16.171 |
| `didOpen` | 73,885 | 16 | 6.844 → 5.611 | 9.333 → 7.494 |
| `depth64` | 129 | 3,072 | 8.825 → 6.302 | 6.047 → 5.974 |
| `records` | 28,166 | 48 | 14.852 → 12.208 | 10.682 → 10.817 |
| `ascii` | 65,538 | 32 | 6.195 → 3.605 | 9.117 → 7.097 |
| `unicode` | 65,534 | 24 | 9.695 → 3.337 | 21.467 → 6.590 |
| `escapes` | 65,538 | 16 | 9.577 → 8.273 | 8.735 → 6.515 |

재현하려면 `fd473cae`에서 시작하고 사용 가능한 CPU를 지정하세요.
각 벤치마크의 `taskset` 명령 두 개를 한 번씩 실행해 예열하세요. 그다음
15쌍을 실행하되 짝수 번째 쌍에서는 `after`를 먼저 실행하세요.

```sh
./bootstrap/stage1
git archive --prefix=out/scan/5a8c543d/ 5a8c543d lib | tar -xf -
git archive --prefix=out/scan/226b7415/ 226b7415 lib | tar -xf -
git archive --prefix=out/scan/7c26943e/ 7c26943e lib | tar -xf -
JIHOOP_LIB="$PWD/out/scan/5a8c543d/lib" out/jihoop build --offline -O3 bench/text.jhp -o out/scan/text-before
JIHOOP_LIB="$PWD/lib" out/jihoop build --offline -O3 bench/text.jhp -o out/scan/text-after
JIHOOP_LIB="$PWD/out/scan/226b7415/lib" out/jihoop build --offline -O3 bench/json_codec.jhp -o out/scan/json-before
JIHOOP_LIB="$PWD/out/scan/7c26943e/lib" out/jihoop build --offline -O3 bench/json_codec.jhp -o out/scan/json-after
taskset -c 4 out/scan/text-before
taskset -c 4 out/scan/text-after
taskset -c 4 out/scan/json-before
taskset -c 4 out/scan/json-after
```

### JSON 필드 이름

`hover` 인코딩이 느려진 원인을 살펴본 뒤 일반적인 필드 이름과 양쪽 따옴표,
콜론을 한 번에 버퍼에 쓰도록 바꿨습니다. 같은 CPU에서 `38e0de6e`의
1단계 컴파일러와 벤치마크로 [여덟 항목](../../bench/results/checked-programs/json-codec-d4b2a17e.tsv)을
다시 측정했습니다. 위와 같은 입력으로 15쌍을 실행했습니다. 아래 두 열은
이번 측정 안에서 라이브러리만 바꾼 결과입니다.

| 인코딩 | `fd473cae` (ms) | `d4b2a17e` (ms) | 빨라진 쌍 |
| --- | ---: | ---: | ---: |
| `hover` | 11.137 | 8.341 | 14/15 |
| `records` | 7.480 | 4.835 | 15/15 |
| `tiny` | 3.867 | 3.982 | 7/15 |
| `ascii` | 5.231 | 5.582 | 7/15 |

필드가 여러 개인 객체에서 개선 폭이 가장 컸습니다. 필드가 하나인 객체와
ASCII 문자열은 중앙값이 늘었습니다. 한글과 이모지, 이스케이프한 따옴표,
줄 바꿈을 섞은 문자열로 따로 17쌍을 측정했을 때는 함수 배치 순서를 바꿔도
인코딩에 4~5% 더 걸렸습니다. 표를 재현하려면 `38e0de6e`에서 위의 JSON
명령을 실행하되 두 라이브러리 버전을 `fd473cae`와 `d4b2a17e`로 바꾸세요.

### JSON 문자열 검사와 인코딩

일반 ASCII 문자가 이어지면 한 번에 8바이트씩 검사합니다. 문서 전체가
이스케이프할 필요 없는 문자열이면 인코더가 검사를 마친 바이트를 그대로
복사합니다. 표는 [벤치마크](../../bench/json_codec.jhp)에서 문서 한 묶음을
처리하는 데 걸린 시간의 중앙값을 보여 줍니다. 화살표 앞은 `8d2ac3b5`, 뒤는 `05420465`의
라이브러리로 측정한 결과입니다.

| 입력 | 문서당 바이트 수 | 문서 수 | 디코딩(ms) | 인코딩(ms) |
| --- | ---: | ---: | ---: | ---: |
| `tiny` | 9 | 49,152 | 11.547 → 11.593 | 4.925 → 4.952 |
| `hover` | 155 | 12,288 | 13.804 → 12.462 | 11.509 → 9.752 |
| `didOpen` | 73,885 | 16 | 6.051 → 5.127 | 7.877 → 6.190 |
| `depth64` | 129 | 3,072 | 6.220 → 5.070 | 5.563 → 5.740 |
| `records` | 28,166 | 48 | 11.686 → 11.461 | 6.457 → 4.765 |
| `ascii` | 65,538 | 32 | 4.385 → 1.419 | 8.641 → 1.137 |
| `unicode` | 65,534 | 24 | 2.811 → 2.161 | 5.578 → 2.604 |
| `escapes` | 65,538 | 16 | 7.952 → 6.411 | 5.455 → 4.286 |

[15쌍 모두](../../bench/results/checked-programs/json-codec-05420465.tsv)에서
`ascii` 디코딩과 인코딩, `unicode` 인코딩이 빨라졌습니다. `unicode`는
`ä서울🌒`을 반복한 문자열입니다. `records` 인코딩은 8쌍에서만 빨라졌습니다.
문자열이 없는 두 입력은 결과가 엇갈렸습니다. `tiny`는 두 중앙값이 모두
약 0.5% 늘었고 `depth64` 인코딩은 3.2% 더 걸렸습니다.

2027년 1월 2일 x86-64 Linux에서 AMD EPYC 9V74의 CPU 4에 고정해
측정했습니다. 같은 실행 파일을 만들려면 아래 명령을 사용하세요.
CPU 번호는 환경에 맞게 바꾸고 두 프로그램을 한 번씩 실행해 예열하세요.
이후 15쌍을 측정하되 짝수 번째 쌍에서는 `after`를 먼저 실행하세요.
각 프로그램은 항목마다 한 번 예열한 뒤 9회 측정한 중앙값을 출력합니다.
표에는 버전별로 이 값 15개의 중앙값을 실었습니다.

```sh
mkdir -p out
dir=$(mktemp -d out/json-codec.XXXXXXXX)
git archive 8d2ac3b5 bootstrap compiler lib proof bench/json_codec.jhp | tar -xf - -C "$dir"
(cd "$dir" && ./bootstrap/stage1 && out/jihoop build --offline -O3 bench/json_codec.jhp -o before)
git archive 05420465 lib | tar -xf - -C "$dir"
(cd "$dir" && out/jihoop build --offline -O3 bench/json_codec.jhp -o after)
taskset -c 4 "$dir/before"
taskset -c 4 "$dir/after"
```

### JSON 객체에서 필드 여러 번 찾기

[필드 벤치마크](../../bench/json_fields.jhp)는 필드 8,192개의 순서를 섞어
읽고 가중합을 확인합니다. 각 객체 안에서 키는 모두 다릅니다. `json.field`는
처음 일치하는 필드를 찾으면 멈춥니다. `json.unique_field`와 `json.lookup`은
이름이 정확히 한 번 나오는지 확인합니다. 객체당 필드가 8개일 때는 첫 번째
값을 찾는 방법이 가장 빨랐습니다. 이번 측정에서 필드가 128개 이상인 경우에는
객체마다 색인을 한 번 만든 뒤 전체 필드를 조회하는 시간이 가장 짧았습니다.

| 객체당 필드 수 | 객체 수 | `field` (ms) | `unique_field` (ms) | `index_fields` + `lookup` (ms) |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 1,024 | 0.415 | 1.070 | 0.858 |
| 128 | 64 | 6.035 | 14.345 | 2.131 |
| 1,024 | 8 | 39.467 | 97.679 | 2.826 |
| 8,192 | 1 | 390.157 | 862.329 | 5.360 |

[9회 측정한 중앙값](../../bench/results/checked-programs/json-fields-cpu4.txt)에
색인 할당과 정렬 시간은 포함하고 디코딩과 검색어 준비 시간은 제외했습니다.
2027년 1월 2일 x86-64 Linux에서 AMD EPYC 9V74의 CPU 4에 고정했습니다.
한 번씩 예열한 뒤 세 방법의 실행 순서를 바꾸며 측정했습니다.
CPU 번호는 실행 환경에 맞게 바꾸세요.

```sh
out/jihoop build --offline -O3 bench/json_fields.jhp -o out/json-fields
taskset -c 4 out/json-fields
```

## 겹치는 바이트 구간 옮기기

[측정 프로그램](../../bench/move.jhp)은 문자를 끼워 넣을 때처럼
`std.bytes.move_within`으로 데이터를 오른쪽으로 한 바이트씩 옮깁니다.
한 묶음의 시간을 잰 뒤 모든 바이트가 맞는지 확인합니다. 표에서 화살표
앞은 `36250a0a`, 뒤는 `4579dcce`의 결과입니다. 시간은 한 묶음의 전체
호출에 걸린 밀리초입니다.

| 한 번에 옮긴 바이트 수 | 호출 수 | `-O0` (ms) | `-O3` (ms) |
| ---: | ---: | ---: | ---: |
| 1 | 127,101 | 1.726 → 1.055 | 0.830 → 0.578 |
| 7 | 107,547 | 2.959 → 2.873 | 1.112 → 1.070 |
| 8 | 104,858 | 2.937 → 1.697 | 1.176 → 0.827 |
| 9 | 102,301 | 3.277 → 1.803 | 1.185 → 0.787 |
| 32 | 65,537 | 5.221 → 1.381 | 1.679 → 0.629 |
| 63 | 44,151 | 5.995 → 1.784 | 2.025 → 0.628 |
| 256 | 14,564 | 7.755 → 1.150 | 2.506 → 0.355 |
| 1,024 | 3,972 | 8.503 → 0.949 | 2.571 → 0.302 |
| 65,536 | 64 | 8.057 → 1.070 | 2.594 → 0.288 |
| 1,048,576 | 4 | 7.927 → 1.043 | 2.619 → 0.286 |

[첫 구현](../../bench/results/checked-programs/move-8d60f683.tsv)은 짧은 구간을
옮길 때 준비 비용이 컸습니다. 두 시작 위치를 같은 상한으로 검사하고
한 바이트는 바로 복사하도록 바꾸었습니다. 7바이트에서 차이는 작았고
`-O3`에서 21쌍 중 17쌍이 빨라졌습니다. 측정한 32바이트 이상 크기에서는
두 최적화 수준 모두 [21쌍 전부](../../bench/results/checked-programs/move-4579dcce.tsv)
빨라졌습니다. 이 결과는 오른쪽으로 한 바이트씩 옮길 때의 측정값입니다.

2027년 1월 2일 x86-64 Linux에서 AMD EPYC 9V74의 CPU 2에 고정했습니다.
`4579dcce`에서 두 프로그램을 아래와 같이 빌드하고 첫 실행은 예열에 쓰세요.
최적화 수준별로 어느 쪽을 먼저 실행할지 번갈아 바꾸며 21쌍을 측정합니다.
프로그램마다 한 묶음을 예열한 뒤 일곱 묶음의 중앙값을 출력합니다.
표에는 각 버전에서 이 값 21개의 중앙값을 실었습니다.

```sh
./bootstrap/stage1
dir=$(mktemp -d out/move.XXXXXXXX)
for rev in 36250a0a 4579dcce; do
  mkdir "$dir/$rev"
  git archive "$rev" lib | tar -xf - -C "$dir/$rev"
  for opt in -O0 -O3; do
    JIHOOP_LIB="$PWD/$dir/$rev/lib" out/jihoop build --offline "$opt" bench/move.jhp -o "$dir/$rev/move$opt"
    taskset -c 2 "$dir/$rev/move$opt"
  done
done
```

## 개발 버전의 검사 시간

두 버전의 컴파일러로 같은 소스에 `check --offline`을 실행했습니다.
Jihoop과 Jem은 릴리스 소스를 사용했고 Jem의 의존성은 잠금 파일에 맞췄습니다.
마지막 두 입력은 한 범위에 이름이 많이 몰리도록 생성한 프로그램입니다.
표는 전체 프로세스 실행 시간의 중앙값입니다.

| 입력 | 횟수 | v0.22.1 (ms) | `0dcbf3d8` (ms) | 기존 시간 / 개선 후 시간 |
| --- | ---: | ---: | ---: | ---: |
| [Jihoop v0.22.1](../../bench/results/integrated/compiler-cpu2.json) | 21 | 3,829.834 | 1,848.699 | 2.07배 |
| [Jem v0.7.0](../../bench/results/integrated/jem-cpu2.json) | 15 | 2,747.029 | 991.140 | 2.77배 |
| [레코드 필드 20,000개](../../bench/results/integrated/names-cpu2.json) | 7 | 38,065.086 | 317.987 | 119.71배 |
| [지역 변수 20,000개](../../bench/results/integrated/names-cpu2.json) | 7 | 13,749.034 | 228.976 | 60.05배 |

입력 이름을 누르면 회차별 측정값을 볼 수 있습니다. [이름 찾기](#이름-찾기)와
같은 방식으로 1단계 컴파일러를 빌드하고 CPU를 고정한 뒤 예열했습니다.
비교를 재현하려면 `0dcbf3d8`에서 그 절의 명령을 실행하세요.
[Jem v0.7.0](#jem에서-창을-닫는-코드)을 준비한 뒤 다음 명령으로 같은
기준 버전과 비교할 수 있습니다.

```sh
out/jihoop bench/names.jhp -- out/perf/v0.22.1/out/jihoop --cpu 2 --repeats 15 \
    --source ../jem-release/src/main.jhp --json out/combined-jem.json
```

아래에서는 변경별 효과를 따로 측정했습니다. 각 비율은 해당 행에서
비교한 두 버전과 입력에만 적용됩니다.

## 이름 찾기

이름이 많은 곳에 색인을 두자 [Jihoop 0.22.1 컴파일러 소스](https://github.com/jihoop-lang/jihoop/tree/v0.22.1/compiler)의
`check --offline` 시간 중앙값이 3.35초에서 2.12초로 줄었습니다.
`v0.22.1`과 `298a90d2`에서 각각 빌드한 1단계 컴파일러로 같은 릴리스
소스를 [21회 검사](../../bench/results/name-lookup/compiler-cpu2.json)한 결과입니다.
이름이 적으면 기존처럼 목록을 순서대로 훑고, 32개부터는 이름으로 선언을
찾을 수 있도록 색인도 만듭니다.

[측정 프로그램](../../bench/names.jhp)은 레코드 또는 지역 변수 목록을
생성하고 모든 값을 더하는 코드도 만듭니다. 측정 전에 두 컴파일러로
프로그램을 실행해 합이 맞는지 확인합니다. 이름이 한 곳에 몰린 대규모
생성 코드에서 개선 폭이 특히 컸습니다. 이름이 16개일 때는 두 컴파일러의
차이보다 측정할 때마다 달라지는 폭이 더 컸습니다.

| 이름 수 | v0.22.1 (ms) | 색인 적용 (ms) | 기존 시간 / 개선 후 시간 |
| --- | ---: | ---: | ---: |
| 필드 16개 | 16.220 | 15.577 | 1.04배 |
| 지역 변수 16개 | 16.242 | 16.571 | 0.98배 |
| 필드 1,000개 | 93.896 | 23.108 | 4.06배 |
| 지역 변수 1,000개 | 46.485 | 24.698 | 1.88배 |
| 필드 5,000개 | 2,005.535 | 65.621 | 30.56배 |
| 지역 변수 5,000개 | 796.881 | 58.888 | 13.53배 |
| 필드 20,000개 | 37,412.353 | 306.592 | 122.03배 |
| 지역 변수 20,000개 | 13,336.900 | 225.216 | 59.22배 |

표는 [입력별 7회 측정](../../bench/results/name-lookup/names-cpu2.json)한
전체 프로세스 시간의 중앙값입니다. 두 실험 모두 한 번씩 예열한 뒤 실행
순서를 번갈아 바꿨습니다. 2026년 12월 28일 x86-64 리눅스에서 AMD EPYC
9V74의 CPU 2로 고정했습니다. JSON 파일에는 컴파일러 해시와 매회 측정한
시간을 나노초 단위로 담았습니다.

현재 소스에서 재현하려면 사용 가능한 CPU 번호로 바꾸거나 `--cpu 2`를
빼세요. 첫 측정 명령에 `--quick`을 붙이면 16개와 1,000개만 검사합니다.
두 번째 명령에는 두 컴파일러가 모두 검사할 수 있는 파일을 지정하면 됩니다.

```sh
./bootstrap/stage1
prev=out/perf/v0.22.1
mkdir -p "$prev"
git archive v0.22.1 bootstrap compiler lib proof | tar -xf - -C "$prev"
(cd "$prev" && ./bootstrap/stage1)
out/jihoop bench/names.jhp -- "$prev/out/jihoop" --cpu 2 --repeats 7 --json out/names.json
out/jihoop bench/names.jhp -- "$prev/out/jihoop" --cpu 2 --repeats 21 \
    --source "$prev/compiler/main.jhp" --json out/compiler.json
```

## 분기가 합쳐질 때의 수명 검사

두 경로가 합쳐지면 컴파일러는 어떤 포인터와 자원이 아직 유효한지
확인합니다. 값을 담았던 슬롯을 따로 기록하면 분기가 합쳐질 때마다
함수의 임시 변수를 전부 훑을 필요가 없습니다. 두 상태가 같은지 판단할
때는 여전히 후보의 내용을 직접 비교합니다.

두 컴파일러 모두 이름 색인을 갖춘 상태에서 위와 같은 방식으로
`check --offline`을 별도로 측정했습니다. 표의 시간은 중앙값입니다.

| 입력 | 횟수 | `0d07c812` (ms) | `fdc7ee4c` (ms) | 기존 시간 / 개선 후 시간 |
| --- | ---: | ---: | ---: | ---: |
| [v0.22.1 컴파일러 소스](../../bench/results/lifetime-paths/compiler-cpu2.json) | 11 | 2,066.478 | 1,648.452 | 1.25배 |
| [연속 분기 20,000개](../../bench/results/lifetime-paths/branches-cpu2.json) | 7 | 56,712.054 | 387.894 | 146.21배 |

[측정용으로 만든 함수](../../bench/branches.jhp)에는 임시 변수가 많지만
각 분기를 지나서도 유효한 값은 몇 개뿐입니다. 프로그램을 실행하면 일치하는
조건이 없을 때, 앞쪽 조건과 마지막 조건에 각각 일치할 때의 결과로
`42 165 20041`이 나옵니다. 재현하려면 위에서 준비한 릴리스 소스와
1단계 컴파일러를 그대로 두고 아래 명령을 실행하세요.

```sh
indexed=out/perf/indexed
mkdir -p "$indexed"
git archive 0d07c812 bootstrap compiler lib proof | tar -xf - -C "$indexed"
(cd "$indexed" && ./bootstrap/stage1)
out/jihoop bench/branches.jhp >out/branches.jhp
out/jihoop bench/names.jhp -- "$indexed/out/jihoop" --cpu 2 --repeats 7 \
    --source out/branches.jhp --json out/branches.json
out/jihoop bench/names.jhp -- "$indexed/out/jihoop" --cpu 2 --repeats 11 \
    --source out/perf/v0.22.1/compiler/main.jhp --json out/lifetimes.json
```

## Jem에서 창을 닫는 코드

[Jem 0.7.0 편집기](https://github.com/jihoop-lang/jem/tree/v0.7.0)에서
창을 닫으면 포인터 필드가 수백 개 있는 레코드를 초기화합니다. 이전에는
수명 검사기가 필드의 기존 값을 찾을 때 방금 쓴 필드까지 반복해 훑었습니다.
이제는 방금 쓴 범위 밖의 오프셋을 찾을 때 그 부분을 건너뛰고, 레코드를
초기화할 때는 기존 필드를 한 번에 지웁니다. 큰 레코드를 값으로 전달할 때
포인터를 빨리 찾을 수 있도록 필드 오프셋에도 색인을 만들었습니다.

Jem의 시작 파일과 잠금 파일에 고정된 의존성을 검사하는 시간의 중앙값이
`fdc7ee4c`의 2,424.831 ms에서 `17e710bc`의 995.169 ms로 줄었습니다(2.44배).
같은 CPU와 방식으로 [15회 측정](../../bench/results/lifetime-paths/jem-cpu2.json)했습니다.
패키지를 받거나 실행 파일을 만들고 편집기를 실행하는 시간은 제외했습니다.

`../jem-release`에 Jem `v0.7.0` 소스를 준비하고 위에서 빌드한 1단계
컴파일러를 사용하세요. 패키지 캐시가 준비돼 있으면 `fetch`에 `--offline`을
붙여도 됩니다.

```sh
previous=out/perf/joins
mkdir -p "$previous"
git archive fdc7ee4c bootstrap compiler lib proof | tar -xf - -C "$previous"
(cd "$previous" && ./bootstrap/stage1)
out/jihoop -C ../jem-release fetch --locked
out/jihoop bench/names.jhp -- "$previous/out/jihoop" --cpu 2 --repeats 15 \
    --source ../jem-release/src/main.jhp --json out/jem.json
```

## 0.12.0 이진 탐색

[측정 프로그램](../../bench/search.jhp)은 짝수 65,536개로 슬라이스를 채우고
키를 262,144번 찾습니다. 각 키를 두 번씩 찾으며 절반은 배열에 없습니다.
실패했을 때 반환하는 `-1`까지 모두 더하면 4,294,770,688이어야 합니다.
[표준 라이브러리 함수](../../lib/std/verified/search.jhp)를 그대로 빌드하고
검증 주석만 지워서 한 번 더 빌드했습니다. **최적화한 두 실행 파일은 모든
바이트가 일치했습니다.** `search-replay/erasure` 테스트는 AArch64와
WASI에서도 이 결과를 확인합니다.

2026년 12월 22일 x86-64 리눅스에서 AMD Ryzen 5 7600의 CPU 4로 고정하고
[측정 프로그램](../../bench/verification.jhp)를 실행했습니다. 두 번 예열한 뒤
순서를 번갈아 바꾸며 [24회 측정](../../bench/results/0.12.0/search-cpu4.json)한
전체 프로세스 시간의 중앙값입니다. 두 검사 모두 호출 코드와 가져온 모듈을
포함합니다. 증명 내보내기에는 검사 시간도 포함됩니다. 재검사에서는
32,731바이트 파일에 담긴 선형 증명 303개만 확인합니다.

| 작업 | 중앙값 |
| --- | ---: |
| 대조군 검사 | 3.690 ms |
| 검증 프로그램 검사 | 28.034 ms |
| 검사와 `--proof` 내보내기 | 28.962 ms |
| `jproof` 재검사 | 1.007 ms |
| 최적화한 대조군 실행 | 12.678 ms |
| 최적화한 검증 프로그램 실행 | 12.643 ms |

실행 시간 두 값은 같은 기계어를 측정한 결과입니다. 작은 차이는 실행마다
생기는 변동을 보여 줍니다. 일반 슬라이스 경계 검사는 실행 파일에 남습니다.
호출자는 입력이 정렬되어 있음을 보장해야 합니다.

x86-64 리눅스에서 `taskset`과 `sha256sum`을 준비하고 저장소 루트에서
실행하세요. 프로세스가 쓸 수 있는 CPU를 지정하거나 `--cpu`를 생략해
자동으로 선택할 수 있습니다.

```sh
./bootstrap/stage1
out/jihoop build jproof
out/jihoop bench/verification.jhp -- --cpu 4 --repeats 24 --json out/search.json
```

## 0.7.0과 최적화한 C 비교

2026년 12월 18일 AMD Ryzen 5 7600 한 대에서 x86-64 리눅스로 정수 작업 17개를
측정했습니다. CPU 4에서 `-O3 -march=native`로 빌드한 GCC 실행 시간을 jihoop 0.7.0
실행 시간으로 나눈 값이 14개 작업에서 1.03을 넘었습니다. 나머지 대조 사례 3개는
차이가 3% 이내였습니다. 격차가 가장 큰 사례는 최적화기가 같은 결과를 보장하면서
실제 계산량을 줄인 경우입니다.

[두 jihoop 버전만 비교](#libjihoop-도입-전후)하면 CPU 4에서 네이티브 실행 시간
중앙값 합계가 0.14% 늘었습니다. [리눅스 호출](#리눅스-런타임)은 최적화한 빌드에서
빨라지고 기본 빌드에서 느려졌습니다. [같은 소스 트리를 컴파일](#컴파일러-성능)하는
`build -O3` 시간도 늘었습니다.

## 표 읽는 법

시간은 프로세스 전체 실행 시간의 중앙값이며 단위는 밀리초입니다. 작을수록
빠릅니다. 마지막 열은 반올림 전의 두 네이티브 실행 시간을 나눈 값입니다. 1보다
크면 jihoop이 빠릅니다. 1과의 차이가 3% 이내면 비슷하다고 분류합니다. 이는 결과를
보고하는 기준이며 통계적 유의성을 뜻하지 않습니다.

- GCC는 16.2.1입니다. 이전 버전은 libjihoop 도입 직전인
  [65e0576](https://github.com/jihoop-lang/jihoop/commit/65e05764f79e12310dedc63ef0d3362e5ee3139a)이며 표시 버전은 0.6.0입니다.
  `v0.6.0` 릴리스로 두 묶음을 두 설정으로 빌드한 실행 파일 네 개도 바이트
  단위로 일치했습니다.
- 네이티브는 `-O3 -march=native`를 뜻합니다. `-O3` 열은 이식 가능한 x86-64
  코드입니다. 각 컴파일러가 자기 버전의 라이브러리로 동일한 벤치마크 소스를
  빌드했습니다. 변환 과정은 [최적화 문서](optimization.md)에서 설명합니다.

## 기존 커널

[jihoop](../../bench/kernels.jhp)과 [C](../../bench/kernels.c) 구현을 비교하거나
[24회 측정값](../../bench/results/0.7.0/kernels-cpu4.json)을 확인하세요.

| 작업 | 입력 | GCC 네이티브 | 이전 네이티브 | 0.7.0 `-O3` | 0.7.0 네이티브 | GCC / 0.7.0 네이티브 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `lcg` | 70,000,000 | 55.149 | 0.211 | 0.175 | 0.171 | 322.032× |
| `mix` | 40,000,000 | 55.142 | 0.230 | 0.176 | 0.172 | 320.368× |
| `gcd` | 1,000,000 | 32.840 | 17.326 | 17.349 | 17.493 | 1.877× |
| `fib` | 38 | 33.948 | 0.179 | 0.171 | 0.170 | 199.883× |
| `dot` | 60,000 | 25.146 | 0.327 | 0.320 | 0.322 | 78.000× |
| `bytes` | 65,536 | 145.413 | 0.357 | 0.282 | 0.281 | 516.963× |
| `stream` | 70,000,000 | 56.341 | 3.754 | 20.877 | 3.702 | 15.219× |

- `lcg`는 생성기의 마지막 상태만 반환합니다. `mix`는 시프트, 마스크와 XOR을 반복한
  결과를 반환합니다. 최적화기는 갱신 연산을 대수적으로 합성합니다. 재귀 피보나치
  함수 `fib`에서는 각 항을 한 번만 계산합니다. 이 세 경우는 최적화 후 시간의
  대부분이 프로세스 시작에 듭니다.
- `stream`은 `lcg`와 같은 생성기에서 7천만 개의 상태를 모두 받아 XOR합니다. 이
  CPU에서는 생성된 코드가 AVX-512를 사용해 교차 배치한 수열 32개를 진행합니다.
  모든 상태가 필요할 때의 처리량을 측정하는 경우입니다.
- `gcd`는 최대공약수 100만 개를 더합니다. 인자가 양수이므로 이진 최대공약수
  알고리즘을 쓸 수 있습니다.
- `dot`과 `bytes`는 매 회 원소 하나를 바꾼 뒤 원소 4,096개의 i64 내적 또는 32 KiB
  바이트 합을 구합니다. 첫 순회 이후에는 바뀐 원소의 기여분으로 합을 갱신할 수
  있습니다.

## 추가 측정

[jihoop](../../bench/throughput.jhp)과 [C](../../bench/throughput.c) 소스에는 입력
반복의 영향을 비교할 대조 사례가 있습니다. 두 프로그램 모두 버퍼 세 개를 64바이트
경계에 맞춥니다.
[개별 표본과 체크섬](../../bench/results/0.7.0/throughput-cpu4.json)을
참고하세요.

| 작업 | 입력 | GCC 네이티브 | 이전 네이티브 | 0.7.0 `-O3` | 0.7.0 네이티브 | GCC / 0.7.0 네이티브 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `dotwin` | 60,000 | 24.797 | 3.731 | 8.303 | 3.726 | 6.655× |
| `dotonce` | 8,192 | 3.837 | 3.724 | 8.303 | 3.730 | 1.029× |
| `bytewin` | 32,768 | 73.401 | 6.625 | 9.756 | 6.353 | 11.553× |
| `above` | 32,768 | 15.384 | 13.634 | 49.233 | 14.153 | 1.087× |
| `axpy` | 50,000 | 20.381 | 0.406 | 0.401 | 0.399 | 51.070× |
| `axpyshift` | 50,000 | 20.945 | 20.718 | 49.620 | 20.743 | 1.010× |
| `fnv` | 40,000,000 | 31.862 | 0.430 | 0.419 | 0.416 | 76.669× |
| `fnvshift` | 40,000,000 | 31.929 | 31.699 | 31.677 | 31.660 | 1.008× |
| `divmod` | 15,000,000 | 55.449 | 33.175 | 32.681 | 32.663 | 1.698× |
| `search` | 1,000,000 | 52.162 | 20.001 | 19.991 | 19.954 | 2.614× |

- `dotwin`과 `dotonce`는 정확히 같은 코드를 실행합니다. 4,096워드 내적 각각의
  오프셋은 `(37 * i + seed) & 8191`입니다. 긴 실행에서는 한 주기를 재사용할 수
  있습니다. 짧은 실행에서는 각 오프셋을 한 번씩 방문합니다. 이 두 번째 입력에서는
  두 컴파일러의 네이티브 실행 시간이 비슷합니다.
- `bytewin`은 이동하는 32 KiB 구간의 합을 구합니다. `above`는 8,192워드 배열에서
  변하는 임계값보다 큰 부호 있는 값의 개수를 셉니다. 어느 입력도 완전한 한 주기에
  이르지 않습니다.
- `axpy`는 매 회 `x[i] += y[i] * scale`로 4,096워드를 갱신합니다. 배율은 현재
  배열의 내용에 의존합니다. 두 벡터가 겹치지 않으면 jihoop은 첫 갱신 이후 나머지
  배율을 합칠 수 있고 다음 배율을 읽을 때 보류한 변경분을 반영할 수 있습니다.
  `axpyshift`는 정렬을 유지하면서 매번 원본 벡터를 바꿉니다. 이 대조 사례에서는 두
  컴파일러의 결과가 비슷합니다.
- `fnv`는 반복되는 64 KiB 바이트 버퍼를 XOR과 곱셈으로 해시합니다. 런타임 검사로
  동등한 주기를 건너뛸 수 있습니다. `fnvshift`는 한 바퀴마다 시작 오프셋을 바꿔
  재사용을 방지합니다. `dotonce`처럼 이 사례에서도 jihoop이 3% 범위 안에서 조금
  앞섰습니다.
- `divmod`는 점화식에서 37로 나눈 부호 있는 몫과 나머지를 모두 씁니다. `search`는
  정렬된 16,384워드에서 하한 탐색을 100만 번 수행합니다.

## 측정 절차

[실행기](../../bench/run.jhp)는 바이너리 네 개를 한 번씩 빌드하고 자신과 자식
프로세스를 논리 CPU 하나에 고정한 뒤 실행 시 사례 번호, 입력 크기와 시드를
전달합니다. 크기가 0, 3, 17인 입력을 검사하고 측정할 입력으로 각 바이너리를 예열한
뒤 매번 측정하면서 부호 있는 64비트 출력이 정확한지 확인합니다. C 프로그램에서는
값이 순환하는 연산에 부호 없는 산술을 씁니다. 측정 시간에는 시작, 할당, 초기화,
계산과 출력이 들어갑니다. 컴파일 시간은 아래에서 별도로 측정합니다.

표에는 CPU 4, 시드 424242와 GCC 16.2.1(Red Hat 16.2.1-3)을 사용했습니다. 이
호스트는 AVX2와 AVX-512F/BW/DQ를 지원합니다. 24회에 걸쳐 순서를 돌려 각 변형이 각
순서에 여섯 번씩 오도록 합니다. JSON 보고서에는 빌드 플래그, SHA-256 해시와 나노초
단위의 모든 표본이 있습니다.

CPU 2에서 시드 20261216으로 [기존 커널](../../bench/results/0.7.0/kernels-cpu2.json)과
[추가 측정](../../bench/results/0.7.0/throughput-cpu2.json)을 12회 반복했습니다.
`dotonce`만 1.033배로 경계선을 조금 넘었고 나머지 16개의 분류는 같았습니다.
CPU와 입력이 함께 바뀌어 이 작은 차이의 원인을 구분하기 어렵습니다.
AArch64와 Wasm의 실행 시간은 측정하지 않았습니다.

## libjihoop 도입 전후

[두 버전 비교](../../bench/results/0.7.0/)에서는 GCC로 출력을 확인하고 두 번
예열한 뒤 이전 버전과 새 버전의 실행 순서를 매번 뒤집었습니다. 각 행은 17개
작업의 중앙값을 한 번씩 더한 밀리초 값이라 오래 걸리는 작업의 비중이 큽니다.
변화율은 새 시간을 이전 시간으로 나눈 값에서 1을 뺀 비율입니다. 양수는 시간이
늘었다는 뜻입니다.

| 설정 | CPU | 시드 | 측정 수 | 이전 (ms) | 0.7.0 (ms) | 변화 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `-O3 -march=native` | 4 | 424242 | 48 | 155.384 | 155.595 | +0.136% |
| `-O3 -march=native` | 2 | 20261216 | 24 | 156.563 | 156.639 | +0.049% |
| `-O3` | 4 | 424242 | 24 | 248.843 | 248.922 | +0.032% |
| `-O3` | 2 | 20261216 | 12 | 247.686 | 247.696 | +0.004% |

두 CPU 모두 네이티브 작업 17개 각각의 중앙값 변화가 2% 미만이었습니다.
1밀리초 미만인 작업은 프로세스 시작과 스케줄링에 특히 민감합니다. 위의 네 가지
빌드 비교는 실행 순서와 표본이 다릅니다.

## 리눅스 런타임

[런타임 측정](../../bench/runtime.jhp)에서는 라이브러리 함수 `os_id`, `os_write`,
`os_map`과 `os_unmap`을 사용했습니다. [CPU 4에서 24회](../../bench/results/0.7.0/runtime-cpu4.json),
[CPU 2에서 12회](../../bench/results/0.7.0/runtime-cpu2.json)씩 두 버전을
번갈아 측정했습니다. 표는 연산당 시간의 중앙값이며 네이티브 설정은
`-O3 -march=native`입니다.

| 빌드 | 작업 | 단위 | CPU 4 전 | CPU 4 후 | 변화 | CPU 2 전 | CPU 2 후 | 변화 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `native` | 시작·종료 | µs | 81.37 | 81.53 | +0.19% | 69.71 | 67.37 | -3.36% |
| `native` | `getpid` | ns | 229.05 | 214.76 | -6.24% | 234.17 | 218.73 | -6.59% |
| `native` | 1바이트 쓰기 | ns | 272.61 | 259.27 | -4.89% | 277.36 | 264.58 | -4.61% |
| `native` | 4 KiB 매핑·해제 | ns | 1,886.67 | 1,852.32 | -1.82% | 1,937.05 | 1,903.55 | -1.73% |
| `-O0` | 시작·종료 | µs | 66.62 | 67.24 | +0.92% | 70.17 | 71.20 | +1.47% |
| `-O0` | `getpid` | ns | 230.01 | 246.79 | +7.29% | 235.44 | 252.06 | +7.06% |
| `-O0` | 1바이트 쓰기 | ns | 277.15 | 294.83 | +6.38% | 280.70 | 297.21 | +5.88% |
| `-O0` | 4 KiB 매핑·해제 | ns | 1,896.73 | 1,933.16 | +1.92% | 1,958.76 | 1,994.96 | +1.85% |

- 시작·종료 시간은 빈 `main`을 표본마다 64번 실행해 평균한 값입니다.
  `posix_spawn`과 `waitpid`를 포함하므로 `_start` 시간만 따로 알 수 없습니다.
  이식 가능한 `-O3`에서 이 프로그램의 ELF 실행 세그먼트는 x86-64에서
  30바이트에서 16바이트로, AArch64에서 28바이트에서 20바이트로 줄었습니다.
- 표본마다 프로세스 ID를 50만 번 확인하거나 `/dev/null`에 1바이트씩 50만 번
  쓰거나 4 KiB를 16,384번 매핑하고 해제했습니다. 루프와 프로세스 비용도
  포함합니다. 실제 디스크 쓰기 성능으로 해석하기는 어렵습니다.
- `-O3 -march=native`에서는 시스템 호출이 루프 안에 인라인됩니다. 기본 빌드에서는
  `__jihoop_syscall6`를 한 번 더 호출합니다. `getpid`와 `write` 모두 최적화
  여부에 따라 시간 변화의 방향이 달랐습니다.

## 컴파일러 성능

[컴파일러 측정](../../bench/selfhost.jhp)에서는 컴파일러를 각각 `-O3 -march=native`로
빌드하고 자기 자신을 바이트 단위로 재현하는지 확인합니다. 두 컴파일러가 동일한
이전 소스와 라이브러리를 처리합니다. 처음 세 행은
[v0.6.0 트리](../../bench/results/0.7.0/selfhost-v0.6.0-cpu4.json)에서 두 릴리스를,
나머지 세 행은 [libjihoop 도입 직전 트리](../../bench/results/0.7.0/selfhost-cpu4.json)에서
도입 전후를 비교합니다. 한 번 예열한 뒤 실행 순서를 매번 뒤집었습니다. CPU 4의
시간은 출력 검증을 제외한 24회 측정의 중앙값입니다.

| 기준과 입력 | 명령 | 이전 (ms) | 0.7.0 (ms) | CPU 4 변화 | CPU 2 변화 | 출력 바이트 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `v0.6.0` | `check` | 22.678 | 23.234 | +2.45% | +1.12% | — |
| `v0.6.0` | `build` | 31.445 | 31.691 | +0.78% | +1.47% | 1,284,236 → 1,282,746 |
| `v0.6.0` | `build -O3` | 43.857 | 45.171 | +3.00% | +4.46% | 293,856 → 292,668 |
| `65e0576` | `check` | 24.067 | 25.365 | +5.39% | -1.15% | — |
| `65e0576` | `build` | 33.234 | 33.970 | +2.22% | +1.00% | 1,379,864 → 1,378,374 |
| `65e0576` | `build -O3` | 46.777 | 48.368 | +3.40% | +4.62% | 315,650 → 314,474 |

CPU 2에서도 12회 측정한 결과 [릴리스 간 비교](../../bench/results/0.7.0/selfhost-v0.6.0-cpu2.json)와
[런타임 도입 전후 비교](../../bench/results/0.7.0/selfhost-cpu2.json) 모두 `build -O3`
시간이 늘었습니다. 각 버전의 소스로 빌드한 최적화 컴파일러 자체의 크기는
v0.6.0에서 292,668바이트, `65e0576`에서 314,474바이트, 0.7.0에서 328,305바이트입니다.
표의 출력 크기는 같은 소스를 컴파일한 결과입니다.

## 재현하기

x86-64 리눅스에서 Git 이력이 있는 체크아웃과 `taskset`, `sha256sum`, GCC를 사용합니다.
위의 과거 결과를 재현하려면
[v0.7.0의 절차](https://github.com/jihoop-lang/jihoop/blob/v0.7.0/docs/ko/benchmarks.md#재현하기)를 따르세요.
[원본 보고서](../../bench/results/0.7.0/)에서 개별 측정값을 볼 수 있고
[기존 측정 결과](../../bench/results/)도 남아 있습니다.

현재 트리와 v0.26.0을 비교하려면 각 버전의 라이브러리로 컴파일러를 빌드하세요.
두 컴파일러가 같은 반복문 조건을 사용하도록 현재 벤치마크 소스를 임시 트리에 복사합니다.
소스가 다르면 실행기가 측정을 시작하기 전에 중단합니다.
[일괄 측정 도구](../../bench/batch.jhp)는 한 번의 실행에서 두 버전을 비교합니다.
CPU 4는 사용 가능한 논리 CPU 번호로 바꾸세요.

```sh
./bootstrap/stage1
prev=$(mktemp -d out/bench-0.26.0.XXXXXXXX)
git archive v0.26.0 compiler lib bootstrap proof project.jhp | tar -xf - -C "$prev"
(cd "$prev" && ./bootstrap/stage1)
mkdir "$prev/bench"
cp bench/kernels.jhp bench/throughput.jhp "$prev/bench/"
for suite in kernels throughput; do
    out/jihoop bench/run.jhp -- --baseline-root "$prev" --suite "$suite" \
        --cpu 4 --repeats 24 --seed 424242 --json "out/$suite.json"
    out/jihoop bench/run.jhp -- --baseline-root "$prev" --suite "$suite" \
        --cpu 4 --repeats 48 --seed 424242 --pair native --json "out/$suite-native.json"
    out/jihoop bench/run.jhp -- --baseline-root "$prev" --suite "$suite" \
        --cpu 4 --repeats 24 --seed 424242 --pair O3 --json "out/$suite-O3.json"
done
out/jihoop bench/runtime.jhp -- "$prev" --cpu 4 --repeats 24 --json out/runtime.json
out/jihoop bench/selfhost.jhp -- "$prev" --cpu 4 --repeats 24 --json out/selfhost.json
```

두 번째 측정은 `--cpu 2`를 사용하고 모든 반복 수를 절반으로 줄입니다.
`bench/run.jhp`의 시드는 20261216입니다. 두 결과를 모두 보관하려면 출력 파일
이름을 구분하세요. 현재 컴파일러만 빠르게 시험하려면
`out/jihoop bench/run.jhp -- --quick`을 실행하거나 `--suite throughput`을 덧붙이세요.
빠른 측정은 입력 크기를 줄입니다. 비교할 버전을 지정하지 않으면 이전 버전 자리에
기본 `-O0` 빌드를 넣습니다. `--only fib stream`으로 측정할 작업을 고르거나
`--help`로 옵션 목록을 확인하세요.
