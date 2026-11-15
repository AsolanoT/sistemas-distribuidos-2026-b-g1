# Explicit INF-06 supplementary launch

The normal full verifier retains its twenty-one-suite plan. INF-06 adds two separately attributable operations: a real persisted-sale check after an owned Sales API restart, and an operator review session that waits for its own stop signal before cleanup. Neither operation may be called a full acceptance.

An explicit, closed `--supplement` option on the existing isolated runner and verifier selects `sales-persistence`, `review-main` or `review-develop`. It requires scope `available`, cannot combine with `--suite`, uses the committed root and the same snapshot/ownership/privacy gates, and records the chosen supplementary suite in the manifest. The result exporter permits only the two fixed supplementary result filenames, never the private login file.

Only review modes publish ports on the outer daemon, restricted to host loopback: main 17773→5173 and 18080→8000; develop 17774→5173 and 18081→8000. Docker's daemon socket/2375 is never published. The review helper receives only the corresponding validated loopback origin. Normal full and sale-persistence modes publish no host ports. An occupied port remains a failure; unrelated listeners are never stopped.

Regression tests precede the launcher implementation: default plan remains twenty-one suites, incompatible flags are refused before resources exist, only closed supplement names are accepted, mapping is fixed, each result is attributed to its exact root, and a passing supplement without its required public result fails export. Existing lifecycle finally blocks continue to retire only owned resources. A live review is explicitly distinct from a completed and cleaned automated fixture.
