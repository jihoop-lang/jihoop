# Jihoop 복구 릴리스 계열

[English](RECOVERY.md)

Jihoop 0.33.0은 기존 언어로 복구하는 릴리스 계열입니다. `v0.29.0` (`1c7da88b01e88317ff0238e063b45fcc54102411`)과
이후 `80f1d06c6e946b5f9a994e2e12bbf9b096c556ab`까지 호환 가능한 네 커밋을
기준으로 합니다. Aleph 이전의 정적 분석 개선과 Jihoox에 필요한 x86-64
좁은 폭 메모리 접근 명령과 이후 복구 검사를 보존합니다.
기존 릴리스와 Lambda 연구는 이력에 남습니다. 기존 `.jhp` 문법과 자체 호스팅
네이티브 컴파일러, C에 가까운 메모리 제어, 내장 큐비컬 증명 검사기를 유지합니다.

## 설계 원칙

- 저수준 프로그램에 별도 소스 문법, 효과 표기, 호스팅 GC를 필수로 요구하지
  않습니다. 시스템 코드와 수학 증명을 같은 언어로 작성합니다.
- 컴파일러가 이미 지원하는 정적 범위와 정수 나눗셈 검사를 기본으로 유지합니다.
  증명 추론과 진단은 단계적으로 개선하고 증명하지 못한 명제를 정리로 받아들이지
  않습니다.
- 필요한 메모리는 명시적으로 할당하고 회수합니다. 기존 도구로 메모리 관련
  계약을 확인하되, 원시 포인터와 외부 함수, 백엔드, 할당 실패까지 저절로
  검증된다고 주장하지 않습니다.
- 네이티브 백엔드와 이식성을 보존합니다. 검증하지 않은 OS 동작, 전체 바이너리의
  정확성, 모든 과거 코드와의 호환성을 보장한다고 말하지 않습니다.
- 과거 연구는 비교 자료로 보존합니다. Lambda의 기능을 가져올 때 실제 호환성
  측면의 이점, 좁은 구현 범위, 통과 및 거부 테스트를 먼저 확보합니다.

## Linux에서 복구 후보 재현하기

```sh
git clone --branch dot/recovery-v0.33.0 --single-branch https://github.com/jihoop-lang/jihoop.git
cd jihoop
./bootstrap/stage1
out/jihoop --version
out/jihoop check compiler/main.jhp
out/jihoop test recovery --offline
out/jihoop test verified_argmax --offline
out/jihoop test system_asm --offline
```

컴파일러 버전은 `0.33.0`입니다. 공식 릴리스가 게시되면 `v0.33.0`
태그를 사용하세요.
저장소 안의 시드를 사용해 부트스트랩할 수 있습니다. Lambda의 `.jhl` 라이브러리와
섞지 말고 같은 체크아웃의 컴파일러와 라이브러리를 사용하세요. 다른 플랫폼과
시드 재현, 추가 테스트는 [기존 부트스트랩 안내](docs/ko/bootstrap.md)를 참고하세요.

## 통합 검증 예제

[`examples/recovery.jhp`](examples/recovery.jhp)는 평범한 `.jhp` 파일 하나입니다.

- 불리언 반전 두 번의 성질을 큐비컬 증명으로 검사하고 동일 함수를 실행합니다.
- 동적으로 선택한 인덱스의 범위를 `requires`로 제한합니다.
- 아레나를 명시적으로 할당하고 `defer release`로 해제하며 반환값의 성질을 검사합니다.
- 두 실행 경로의 콘솔 출력을 확인합니다.

```sh
out/jihoop run examples/recovery.jhp
out/jihoop run examples/recovery.jhp -- on
# 각각 false 42, true 42

out/jihoop build jproof --offline
out/jihoop check --proof out/recovery.jpc examples/recovery.jhp
out/jproof out/recovery.jpc
# checked linear proofs: 16
# checked heap paths: 1

out/jihoop emit-core --static-safety -O0 examples/recovery.jhp
```

회귀 테스트는 최적화 수준 `-O0`, `-O3`에서 두 실행 경로를 확인하고, 출력된
Core에 `bounds`, `index`, `endpoint` 검사 명령이 없는지 검사합니다. `jproof`로
증명서를 다시 확인하며, 정리를 틀리게 바꾸기, 호출 인덱스 범위 위반, 아레나
해제 후 읽기, 잘못된 반환값 계약의 네 변경을 각각 거부해야 통과합니다.

지원되는 검사기와 메모리 모형 안에서 이 프로그램의 구체적인 성질을 확인하는
검사이지, 컴파일러와 임의 프로그램의 전체 정확성을 증명한 것은 아닙니다.
런타임과 자원의 충분성, 분석하지 못하는 메모리 별칭, FFI, 기계어 의미론,
증명 커널의 건전성은 별도의 근거가 필요합니다. 자세한 제한은
[검사 보장 범위](docs/ko/safety.md)를 참고하세요. 메모리나 실행 시간에 대해
일반적인 상한을 보장하는 검사도 아닙니다.

## 실제 선택 알고리즘 검증하기

[`examples/verified_argmax.jhp`](examples/verified_argmax.jhp)는 네 개의
부호 있는 측정값에서 **가장 먼저 나타나는 최댓값**의 인덱스와 값을 반환합니다.
측정값은 비교만 하므로 `i64` 전체 범위를 허용합니다. 계약은 유효한 인덱스,
그 위치의 실제 원소, 모든 원소에 대한 최대성, 앞선 원소보다 엄격히 크다는
성질을 증명합니다. 큐비컬 정리는 정수 계약 증명서를 재사용해 인덱스의 범위와
모든 원소가 같을 때 인덱스 0을 선택한다는 두 성질을 보여 줍니다.

```sh
out/jihoop run examples/verified_argmax.jhp
out/jihoop test verified_argmax --offline
```

테스트는 기호 증명과 내보낸 큐비컬 목표 두 개를 독립 검사하고, `-O0`와 `-O3`에서
예제를 실행하며, 대표 부호 정수 다섯 값의 조합 625개를 확인합니다. 또한
동률 비교 조건 변경, 마지막 비교 누락, 잘못된 인덱스, 틀린 정리를 각각 거부해야
통과합니다. 625개는 네이티브 회귀 검사이고 소스 계약은 검사기의 모형에서
임의의 네 정수 입력을 다룹니다. 컴파일러 전체의 정확성을 보장하지는 않습니다.

## 다음 작업

새 문법과 프런트엔드를 변경하기 전에 이 검사를 기준으로 사용자 흐름을 유지합니다.
실제 컴파일러와 libmath에서 드러난 구체적인 문제를 회귀 테스트로 재현하고
각각 개선합니다. 호환성이 검증되고 선택된 후보가 생길 때까지 릴리스와 아카이브
이력을 그대로 보존합니다.
