# Where this folder comes from

A copy of `pstack/skills/statechart/scripts` from [cursor/plugins](https://github.com/cursor/plugins), by Lauren Tan (poteto), MIT (see `LICENSE`), at commit `af458a9b16b38f5777f6961c27cd628910380dfa`. Its `test/` folder (4.3 MB) is left out.

What we changed:

| File | Change |
|---|---|
| `backends/chart-page.ts` | New. Writes `chart.json`, which `../scripts/page.py` turns into the page |
| `pipeline.ts` | Calls it |
| `run.ts`, `backends/cfg.ts`, `ir.ts` | A model of 500 to 50,000 states gets one more run that dumps every state, for the maps on the page. `chart.mmd` and `report.md` stay as they were |
| `frontends/view.ts`, `ir.ts` | A view can export `rules`: one plain sentence for each rule name |
| `statechart.ts` | The help text names `rules` |
| `run.ts` | Runs [TLA-ts](https://github.com/aidenybai/tla-ts) with npx in place of Java and mise, after the idea in [cursor/plugins#1151](https://github.com/cursor/plugins/pull/1151). The version is pinned, and `-Dtla-ts.tlc=1.7.4` makes it print what this engine reads. `TLA2TOOLS` still runs the original TLC |
| `frontends/coverage.ts`, `run.ts`, `ir.ts`, `backends/report.ts` | Names the steps that never ran, from [cursor/plugins#1303](https://github.com/cursor/plugins/pull/1303) |

We do not copy TLA-ts here. Its licence is MIT with two added limits: no use as AI training or evaluation data, and no selling it, without permission.

To take a newer version: copy the new `scripts` folder over this one without `test/`, make the changes above again, run `../scripts/test_check_tla.py`, then run the upstream tests against this copy. To take a newer TLA-ts, run the same models with it and with `TLA2TOOLS`, and compare `report.md` and `chart.mmd`.
