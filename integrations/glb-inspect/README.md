# GLB 动画采样时间 / GLB clip sample times

两段动画都长两秒，第一帧可能不在同一时刻。把两个文件分别交给检查器，先比较同一动作的起止秒数，再到目标引擎的相同时刻查看挂点。有意留白可以保留。

Two clips can both span two seconds and start at different times. Inspect each trusted local GLB 2 file separately. Compare the intended clips by index, then check the same instants in the receiving engine. A delayed start can be intentional.

## 使用 / Use

在 Tools 根目录查询。执行须在已准备的独立 Tools home 内，使用本机 Node.js 20+。下列路径用自己的文件替换。没有附带模型，也不安装依赖。
Discover from the package root. Run from a prepared external Tools home with Node.js 20+ available on PATH. Supply your own local file. No model or installer is included.

~~~text
python toolbox.py list --workflow game-development --tool glb-inspect
python toolbox.py request --workflow game-development --tool glb-inspect --action inspect
python prepare_home.py --home <new-external-directory>
cd <new-external-directory>
python toolbox.py run --workflow game-development --tool glb-inspect --action inspect -- --model "assets/clock.glb"
~~~

单独复用时保留此目录及许可，进入其副本，运行 `node glb-inspect.mjs "clock.glb"`。用 `node --test test-glb-inspect.mjs` 可运行合成样本。
For standalone use, keep this complete directory with its notices. From a separate copy run `node glb-inspect.mjs "clock.glb"`. Run the synthetic checks with `node --test test-glb-inspect.mjs`.

## 结果 / Read the result

- `animation_time_ranges[i]` 与 `structure.animations[i]` 按序号对应。同名片段分别读。起点取全部可读采样器的最早时间，终点取最晚时间，跨度为两者之差。保留旧的 `duration` 字段。它无法说明播放是否从零开始。
- `start_seconds`, `end_seconds` and `span_seconds` come from embedded float time samples across the clip. An export from 0.04 to 2.04 seconds spans 2 seconds. The legacy rounded duration alone cannot establish the time origin or the engine's playback length.
- 没有动画时返回空数组。缺样本或不支持的压缩时间视图可返回三个 `null`。不要把未知当零。外部或稀疏时间数据及非法采样会拒绝。结构信息不保证蒙皮、接地、画面、授权或完整格式有效。
- The inspector skips external resources. Empty or unmeasured ranges can be null even on a readable file. Invalid, sparse or external time inputs can fail inspection. Mesh bounds omit world transforms and animated poses. A matching input hash covers the two reads only.
- Node 退出码 / Node exit codes — `0` inspected, `2` partial, `1` invalid or unreadable. Read the JSON status. The launcher can separately report `check_incomplete` with code 2.

## 来源 / Provenance

[Unmodified OpenGame parser](vendor/opengame/game-glb-inspect.mjs) · [nexu-io/opengame at ef231c7](https://github.com/nexu-io/opengame/blob/ef231c783e3b83aed69bf6d8d53380eeea06de45/scripts/game-glb-inspect.mjs) · [Apache-2.0](vendor/opengame/LICENSE.txt) · [source hashes](vendor/opengame/source.json). Original host files follow the Tools license. Keep both licenses when copying the directory.
