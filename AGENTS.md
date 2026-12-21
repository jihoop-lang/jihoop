# Working across the Jihoop Project

This workspace contains independent Git repositories. Read the README and
local instructions in each repository you touch. Check its Git status and
preserve the user's work. Write `AGENTS.md` files in English. For a new
project, point its local guide to `../.github/AGENTS.md` and describe its
own design decisions and test commands.

## Improve the tools you use

Every project can improve its dependencies. Apply this principle to any
library, framework, tool or language, including ones added in the future.
One real application can reveal a shared bug or a missing capability.
Look for these opportunities even when the request only mentions the app.

1. While building a feature, notice where you copy helpers, depend on private
   details, pack typed values into integers or reconstruct arguments as text.
   Reduce the problem to a small example and state the expected behavior.
   Judge the cost by its effect on correctness and maintenance. Line count
   alone is a poor guide.
2. Check the public API, the revision the caller actually uses and how other
   callers solve the same problem. Follow the problem through dependencies
   until you find the component responsible for the behavior.
3. Use an existing API when it fits. If it was hard to discover, improve its
   documentation or examples. When a shared fix is in scope, correct the bug
   or add the smallest useful capability in the component that owns it. Use
   the improvement in the original caller. Keep product decisions in the app.
   Avoid adding public APIs for hypothetical needs.
4. Test the behavior in the owning component and the original user workflow.
   Cover boundary and failure cases, check affected consumers and remove
   obsolete workarounds. Update user-facing docs and examples in English and
   Korean when behavior changes.
5. Before finishing, review any remaining workarounds. If an upstream fix
   is outside the task or the source is unavailable, report the reproducer,
   impact, relevant paths and a concrete proposed fix. Keep any necessary
   workaround small and explain when it can go.

## Examples of where to make a change

- If Backspace in jpm splits a visible character, check `tui/src/unicode.jhp`.
  Test the character boundary in tui and replay the edit in jpm's search box.
  Package filtering and install decisions belong in jpm.
- If a future GUI app must implement Tab navigation in every dialog, check
  whether the framework can handle focus traversal. Add that capability
  there if missing. The app chooses the controls and their order.
- A manual that needs to repair generated links may expose a Folio bug.
  A repeated proof workaround may point to a missing lemma in libmath.
- For language semantics, check `jihoop/compiler` or `jihoop-script/compiler`.
  Check each language's `lib/std` for shared operations, `jihoop/lib/libjihoop`
  for OS interfaces and `jihoop/compiler/pkg` for dependency resolution.

## Write tests for people

Keep the project entry and dependencies in `jihoop.jihoop`. Use `build.jbuild`
for build targets and named test groups. When a group grows, include an
explicit `tests/topic.jtest` file. Give each case a stable ID, a short
behavior description and an observable expectation. Prefer `run` or `exec`
with separate arguments and expected results. Use `each` and `case` for
tables, `native` for public Jihoop checks and `script` for stateful checks.
Keep shared helpers in `testing/`. Register every test in the plan, including
tests that require extra tools. Do not add private test runners.

Use `jbuild test --groups` for an overview, `jbuild test --list` for IDs and
`jbuild test --show GROUP/CASE` to review the actual test. Check that a new
case passes alone and with its group. See `../jbuild/README.md` for examples.

## Verify changes across repositories

- From the workspace root, bootstrap a first binary with `./jbuild/bootstrap`
  and put `$PWD/jbuild/out` on PATH. Run `jbuild build` to prepare local tools.
  Use `jbuild -C REPO test` in each affected repository and exercise the
  consumer. Run `jbuild test installed` to check the installed tools together.
- Edit the source repository. Treat `.jihoop/deps` as a cache. From the
  consumer's manifest directory, `jihoop path NAME` shows the resolved path
  and `jihoop fetch --local NAME DIR` fetches a locked commit. To test a new
  local commit selected by the manifest, use `jihoop update NAME --local DIR`.
  Check that the consumer uses the intended revision.
- Jihoop must bootstrap from the seed without Script. For compiler changes,
  run `jbuild -C jihoop build bootstrap` to compare stages 2 and 3. For typing changes,
  test accepted and rejected programs. For Script, check direct execution,
  standalone builds and the native bridge.
- Run `jbuild test` for all regular cases, then `jbuild test jihoop:bootstrap
  libmath:script :cross :site` for seed, model, cross-target and site checks.
  Use `jbuild test --all` to include every optional group. See
  `.github/CONTRIBUTING.md` for prerequisites.
