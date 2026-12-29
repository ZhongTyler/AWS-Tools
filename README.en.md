# Tools

Original work by ZhongTyler is licensed under [MIT + NO CLAUDE (MITNC-1.0)](LICENSE). Section 2 excludes Anthropic and other defined parties. Independent users may choose their tools for their own non-Anthropic purposes. Third-party material and earlier versions retain their respective terms.

[2.5.0 · Scoped discovery, source checks and recovery](docs/release-2.5.0.md)

Choose from 20 tools across 17 optional workflows. Run `python toolbox.py list --workflow game-development --tool glb-inspect` to find the [offline GLB inspector](integrations/glb-inspect/README.md). It reads clip sample times from a local file with Node.js. No model assets or service setup are included.

[2.4.0 · Release and recovery](docs/release-2.4.0.md)

[简体中文](README.md)

Configure optional source, processing and local-model tools.

This repository is the independent publication authority for Tools. Start with the [domain guide](README.md) and the [module contract](module.json). Follow the listed runtime prerequisites. User projects, facts, accounts and runtime stay in user-owned locations. AWS and meta are optional collaboration and governance integrations.

```text
python .module/module_manager.py verify
python .module/module_manager.py related
python .module/module_manager.py audit --target <workspace> --modules <related-id>
python .module/module_manager.py fetch --target <workspace> --modules <related-id> --apply
```

Review existing workflows, ownership and interfaces before retrieval. The manager reuses a matching verified module and preserves existing directories and edits. Fetching a peer does not run its services or complete a business integration. See [cooperation](docs/module-cooperation.md) for handoff and recovery.

<!-- module-panorama:start -->
```mermaid
flowchart LR
    game_presentation["GamePresentation"]
    knowledge["Knowledge"]
    research["Research"]
    skills["Skills"]
    tools["Tools"]
    tools -.-> game_presentation
    tools -.-> knowledge
    tools -.-> research
    tools -.-> skills
```

虚线表示可选协作。具体用途与接口见 module.json 和协作说明。 / Dashed edges indicate optional cooperation. See module.json and the cooperation guide.
<!-- module-panorama:end -->

The [AWS overview](https://github.com/ZhongTyler/AgentWorkSpace) presents the full module network. This module retains original third-party notices and the reviewed 1.30.0 source record. Independent module versioning starts at 2.0.0.

[Packaging order and dual integrity](docs/packaging-integrity.md)

[2.1.0 changes and upgrade/recovery](docs/release-2.1.0.md)

[2.2.0 Git scope preflight and upgrade/recovery](docs/release-2.2.0.md) · [git-scope](integrations/git-scope/README.md)

Tools 2.2.0: **17 tools / 15 optional workflows**. [git-scope](integrations/git-scope/README.md) · [sprite-diagnostics](integrations/sprite-diagnostics/README.md) · [demo-support](integrations/demo-support/README.md).
