# Working on jihoop

Before introducing a compiler-only helper, check whether the same operation
appears in the sibling Script compiler or applications. Keep platform layouts in
libjihoop and shared operations in std. Test accepted and rejected examples when
changing typing or inference.

Keep the native compiler buildable from the bundled seed without Script. Run
`./dev bootstrap` and `./dev test`. For target changes also run `./dev test
--cross`. Check `./dev bootstrap --from-jihoo` when the historical toolchain is
available.

In a sibling checkout, see `../.github/AGENTS.md` for cross-project guidance.
