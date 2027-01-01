# Jihoop으로 부팅하는 커널

[English](README.md) · [스케줄링 정책](round_robin.jhl) · [선점 예제](preempt.jhl) · [보드 연산](../../lib/kernel.jhl)

## 부팅 전에 버튼 동작 재현하기

[램프](lamp.jhl)는 버튼을 새로 누를 때만 상태가 바뀝니다. 누른 채로
있으면 그대로입니다. PC 프로그램과 두 커널이 모두 `sample`을 호출합니다.
입력 `001110011010`에 셋 다 `..#####...##`와 줄바꿈을 출력합니다.
`101`은 두 번 눌렀으므로 `##.`가 나옵니다.

```sh
out/jihoop run examples/kernel/lamp.jhl
out/jihoop eval 'replay("101")' examples/kernel/lamp.jhl
out/jihoop prove examples/kernel/lamp.jhl
out/jihoop verify examples/kernel/lamp.jhl
out/jihoop build --target x86_64-multiboot -o out/lamp.bin examples/kernel/lamp.jhl
out/jihoop build --target aarch64-virt -o out/lamp.elf examples/kernel/lamp.jhl
```

`light`를 버튼이 눌려 있을 때마다 상태를 바꾸도록 수정해 보세요.
부팅하기 전에 `hold` 정리가 오류를 잡습니다. 원래대로 돌리고
[스택 한도](../../docs/stack.ko.md)를 96바이트로 낮추면 x86-64의
상한은 88바이트, ARM64의 상한은 112바이트라서 ARM64에서 한도를 초과합니다.
아래 함수를 정의한 뒤 `boot_jihoop_pc out/lamp.bin`을 실행하거나 ARM64
명령에 `out/lamp.elf`를 넣어 결과를 비교해 보세요.

## Multiboot

저장소 루트에서 Multiboot v1 이미지를 만듭니다. 컴파일러가 시작 코드,
페이지 테이블 초기화, 인터럽트 처리, 스케줄러 진입점과 작업 코드를
생성합니다. QEMU는 부팅할 때만 필요합니다.

```sh
out/jihoop prove examples/kernel/round_robin.jhl
out/jihoop build --target x86_64-multiboot -o out/round.bin examples/kernel/round_robin.jhl
out/jihoop build --target x86_64-multiboot -o out/preempt.bin examples/kernel/preempt.jhl
```

QEMU가 설치된 셸에서 실행하세요. 디버그 종료 장치를 사용하면 게스트가
성공한 경우 호스트의 종료 코드는 33이고, 실패한 경우에는 35입니다.

```sh
boot_jihoop_pc() {
    status=0
    qemu-system-x86_64 -accel tcg -machine pc -smp 1 -m 32M \
        -nodefaults -display none -nic none -no-reboot \
        -debugcon stdio -device isa-debug-exit,iobase=0xf4,iosize=0x04 \
        -kernel "$1" || status=$?
    test "$status" -eq 33
}
boot_jihoop_pc out/round.bin
boot_jihoop_pc out/preempt.bin
```

첫 커널에서는 두 작업이 한 글자씩 번갈아 쓰며 `Jihoop 0.32` 한 줄을
완성합니다. 각 작업이 자기 위치를 따로 기억합니다. 출력 직전에도 타이머가
작업을 멈출 수 있습니다. 각 작업은 0번 공유 바이트에서 출력이 끝난 글자
수를 확인하고 자기 차례일 때만 씁니다. 글자를 쓴 뒤 다음에 실행될 때
차례를 넘깁니다. 두 번째 작업이 먼저 실행되더라도 첫 글자는 `J`입니다.

두 번째 커널은
`P` 한 줄을 출력합니다. 첫 작업은 한 번도 잠들지 않습니다. 타이머가 이 작업을
중단하고 8번 스택의 관찰자를 실행한 뒤 처음 작업을 재개하고 다시 선점해야
관찰자가 공유 메모리 양 끝의 값을 모두 확인할 수 있습니다.

## QEMU virt의 ARM64 커널

같은 소스에서 GICv2와 PL011 UART가 있는 단일 코어 QEMU virt용
독립 ELF64 이미지를 만듭니다.

```sh
out/jihoop build --target aarch64-virt -o out/preempt.elf examples/kernel/preempt.jhl
qemu-system-aarch64 -M virt,gic-version=2 -cpu cortex-a53 -m 128M -smp 1 \
    -nographic -monitor none -nic none -kernel out/preempt.elf
```

`P` 한 줄을 출력하고 PSCI로 전원을 끕니다. 신뢰하는 예제를 자동 검사할 때는
`-semihosting-config enable=on,target=native`를 추가하면 성공과 실패가
호스트 종료 코드 0과 1로 구분됩니다. 세미호스팅은 게스트의 호스트 접근 권한을
넓히므로 다른 이미지에서는 꺼 두세요.

[ARM64 보드](../../compiler/armboard.jhl)는 스케줄러와 작업을 EL1에서
실행합니다. 범용 타이머가 약 100 Hz로 IRQ 27을 발생시킵니다.
0x40200000에 최대 14 MiB 이미지를 적재하고 각 1 MiB 스택 영역에
4 KiB 보호 페이지를 둡니다. 쓰기 가능한 메모리에서는 코드를 실행할 수
없습니다. 입력 연산은 시리얼 데이터를 읽습니다. 두 보드는 같은 커널 ABI를 씁니다.

## 진입점

```jhl
import "../../lib/kernel.jhl" { KernelStep, schedule, emit, finish }

def kernel(id: U64, state: U64, tick: U64, input: U64): KernelStep =
    if id == 0 then schedule(0, 1) else
    if state == 0 then emit(1, 65) else finish()
```

한 호출은 두 워드로 구성된 `KernelStep(next, action)`을 반환합니다.
어댑터가 `next`를 해당 작업의 상태로 보관합니다. 스케줄러와 작업의
초기 상태 및 입력은 0입니다. 첫 타이머 인터럽트의 tick도 0입니다.

- **0번**은 인터럽트마다 한 번 실행되는 스케줄러입니다. 직전에 실행한
  작업 번호가 입력으로 들어옵니다. `schedule(next, id)`로 1~8번 작업 중
  하나를 선택하거나 0을 선택해 대기합니다. 잘못된 번호는 실패로 종료합니다.
- **1~8번**은 각각 독립된 스택에서 실행됩니다. 계산 중에 선점될 수 있으며,
  다음 차례가 오면 저장했던 명령어 위치에서 이어서 실행합니다.
- **모든 번호**에서 `finish()` 또는 `fault()`로 실행을 끝낼 수 있습니다.

| 작업 연산 | 결과 |
|---|---|
| `emit(next, byte)` | 한 바이트를 출력하고 다음 차례까지 대기 |
| `waitTick(next)` | 다음 차례까지 대기 |
| `continueTask(next)` | 대기 없이 계산 계속 |
| `pollInput(next)` | 입력 한 바이트, 입력이 없으면 256 |
| `readShared(next, offset)` | 0으로 초기화한 64 KiB 공유 영역에서 한 바이트 읽기 |
| `writeShared(next, offset, value)` | 한 바이트 쓰고 0 반환 |

읽은 값은 다음 호출의 `input`에 들어갑니다. 다른 연산은 0을 전달합니다.
바이트는 하위 8비트, 오프셋은 하위 16비트를 씁니다. PC의 출력은 디버그
포트 0xe9와 VGA 텍스트 메모리로 보내며 입력은 PS/2 스캔 바이트입니다.
공유 영역은 코드와 스택, 페이지 테이블에서 분리되어 있습니다.

## 증명과 한계

스케줄러가 실행 가능한 작업만 선택한다는 성질과 연속 두 번 준비된 작업은
두 결정 안에 선택된다는 성질을 증명합니다. `decide`는 불리언 준비 상태의
조합을 검사합니다. [불공정한 예](../../tests/kernel_fairness.reject)에는
반례가 나와야 합니다. 이 정리는 모델의 스케줄링 결정을 다룹니다. 타이머와
호출이 정상이고 실행 결과가 모델과 일치한다는 전제가 있습니다.
[부트스트랩](../../compiler/pcboot.jhl), [인터럽트 코드](../../compiler/pctasks.jhl),
하드웨어와 스택 사용량은 증명 범위 밖입니다.

이 커널은 단일 코어 가상 머신에서 실습하기 위한 것입니다. PC 보드는
첫 4 MiB 안에서 필요한 영역을 항등 매핑합니다. NX가 필요하고 이미지는
1 MiB 이내여야 합니다. 시작 후에는 코드 페이지를 읽기 전용, 쓰기 가능한
페이지를 실행 불가로 설정합니다. 작업마다 124 KiB 스택 앞에 4 KiB 비매핑
보호 페이지를 둡니다. [스택 초과 예제](../../tests/kernel_overflow.jhl)는
보호 페이지에 닿으면 별도의 예외 스택으로 전환해 `!`를 출력하고 상태 35로
종료합니다. 보호 페이지가 스택 크기에 대한 정적 증명을 제공하지는 않습니다.
약 100 Hz의 PIT 인터럽트가 범용 레지스터와 하드웨어 인터럽트
프레임을 보관하고 전환합니다. 생성 코드는 부동소수점이나 SIMD 상태를
쓰지 않습니다. 스케줄러는 인터럽트를 끄고 실행하므로 짧게 작성하세요.
런타임이나 힙에 의존하는 코드는 거부합니다. 사용자 모드 격리,
파일시스템과 네트워크 스택은 제공하지 않습니다. 가상 머신에서 실행하세요.
