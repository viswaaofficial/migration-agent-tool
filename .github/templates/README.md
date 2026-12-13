# templates/ - Artifact Templates

Fill-in-the-blank templates for every artifact the agents produce. The
agents read the matching template **before** writing an artifact, so the
output shape is consistent across every migration and every team.

| Template | Used by | Phase | Produces |
|---|---|---|---|
| [migration-plan.template.md](./migration-plan.template.md) | `migration-planner` | 3 (draft), 4 (finalise) | `migration-plans/<slug>/migration-plan.md` |
| [handoff.template.json](./handoff.template.json) | `migration-planner` | 1 (create), every phase (update) | `migration-plans/<slug>/handoff.json` |
| [execution-checklist.template.json](./execution-checklist.template.json) | `migration-executor` | 5 | `<slug>-migration/.sdd/execution-checklist.json` |
| [project-readme.template.md](./project-readme.template.md) | `migration-executor` | 6 | `<slug>-migration/README.md` |
| [env.example.template](./env.example.template) | `migration-executor` | 6 | `<slug>-migration/.env.example` |

## Rules

- Templates define **shape**, not content. Never copy example values from a
  template into a real artifact.
- Keep section numbers and identifier prefixes (`REQ-`, `PH-`, `VAL-`,
  `RSK-`, `ASM-`, `Q-`, `CFG-`, `T-`) exactly as defined in
  [../docs/artifacts_layout.md](../docs/artifacts_layout.md).
- To change an artifact's shape for your organisation, edit the template and
  the schema section of `artifacts_layout.md` together, so the agents,
  playbooks and documentation stay aligned. See
  [../docs/customization_guide.md](../docs/customization_guide.md).
