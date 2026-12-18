"""Compare cubical transport, word reduction, torus degrees and the native stack."""

from itertools import product
import random

from algebra import integer


LETTERS = {"a": "PosA", "A": "NegA", "b": "PosB", "B": "NegB"}


def reduce_pairs(s):
    # Different algorithm from the stack in the library and example.
    while True:
        old = s
        for pair in ("aA", "Aa", "bB", "Bb"):
            s = s.replace(pair, "")
        if s == old:
            return s


def path(rng, n):
    if n == 0:
        return "refl(crossing)", ""
    if n == 1:
        word = rng.choice("ab")
        p = "loop" + word.upper()
    else:
        k = rng.randrange(1, n)
        left, x = path(rng, k)
        right, y = path(rng, n - k)
        p, word = f"concat({left},crossing,{right})", x + y
    if rng.randrange(2):
        return f"sym({p})", word[::-1].swapcase()
    return p, word


def spelling(s):
    term = "blank"
    for c in s:
        term = f"snoc({term},{LETTERS[c]})"
    return term


BAD = (
    "theorem bad: Path(Word,readLoop(loopA),readLoop(loopB)) {refl}",
    "theorem bad: Path(Bool,verdict(decideEightLoop(loopA,sym(loopA))),true) {refl}",
    "theorem bad: Path(Bool,cancels(PosA,PosA),true) {refl}",
    "theorem bad: Path(Bool,cancels(NegB,PosB),false) {refl}",
    "theorem bad: Path(Word,mulWord(generatorA,generatorB),mulWord(generatorB,generatorA)) {refl}",
    "def bad: Reduced(snoc(snoc(blank,PosA),NegA)) {((star,refl),refl)}",
    "theorem bad: Path(Lattice,fst(eightDegrees)(classA),northDegree) {refl}",
    "def bad: Path(EightLoops,loopA,loopB) {verdictTrue(decideEightLoop(loopA,loopB),refl)}",
)


def run(tmp, compiler, invoke):
    source = tmp / "eightgroup.jhp"
    header = ('import "@libmath/topology.jhp" *\n'
              'import "@libmath/topology/abelianization.jhp" *\n'
              'import "@libmath/topology/wordstack.jhp" *\n')
    rng = random.Random(914307)
    checks = []
    for i in range(156):
        p, s = path(rng, i % 13)
        word = reduce_pairs(s)
        w, normal = spelling(s), spelling(word)
        z = f"loopClass(FigureEight,crossing,{p})"
        degree = f'({integer(s.count("a") - s.count("A"))},{integer(s.count("b") - s.count("B"))})'
        equations = (
            f"Spelling,fst(transport(path j=>fst(eightGroupPath(j)),{z})),{normal}",
            f"Spelling,readFrom(blank,stackStep,{w}),{normal}",
            f"Bool,verdict(decideEightLoop({p},spell({normal}))),true",
            f"Spelling,fst(inverseWord(readLoop({p}))),{spelling(word[::-1].swapcase())}",
            f"Lattice,fst(eightDegrees)({z}),{degree}",
            f"Lattice,fst(wordDegrees)(readLoop({p})),{degree}",
        )
        checks.append("".join(f"theorem r{i}_{j}: Path({eq}) {{refl}}\n" for j, eq in enumerate(equations)))
    for start in range(0, len(checks), 13):
        source.write_text(header + "".join(checks[start:start + 13]))
        invoke(compiler, "check", source)

    for bad in BAD:
        source.write_text(header + bad + "\n")
        invoke(compiler, "check", source, status=1, error="refl endpoints differ")

    example = "examples/eight.jhp"
    ir = invoke(compiler, "emit-core", example, output=None).stdout
    assert b"call cancels " in ir
    assert all(name not in ir for name in (b"readLoop", b"spell", b"transport", b"stackCorrect", b"decideLetter"))

    words = ["".join(t) for n in range(6) for t in product(LETTERS, repeat=n)]
    words.extend("".join(rng.choices("aAbB", k=n)) for n in (63, 257, 4097))
    words.extend(("a" * 4096 + "A" * 4096, "abBA" * 2048, "abAB" * 2048))
    binary = tmp / "eight"
    for flags in ([], ["-O3"]):
        invoke(compiler, "build", *flags, example, "-o", binary)
        for start in range(0, len(words), 128):
            batch = words[start:start + 128]
            expected = "".join(f"{s} -> {reduce_pairs(s) or '1'}\n" for s in batch)
            invoke(binary, *batch, output=expected)
        invoke(binary, "aBx", status=1, error="expected a, A, b or B")
    print(f"Figure eight, {len(checks)} loop calculations, {len(words)} native words and {len(BAD)} rejections passed")
