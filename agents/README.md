# SYNA AI Studio Agent Registry

This directory defines the 35 specialist roles requested for SYNA AI Studio.

## Important distinction

The registry is a configuration and orchestration contract. It does **not** install 35 independent AI models or grant them autonomous reasoning by itself. To execute an agent, the platform still needs:
- an agent runtime/orchestrator;
- a model provider or locally hosted model;
- tool adapters and explicit permissions;
- task input/output schemas;
- execution logs and tests.

Until those are connected and tested, every agent remains `enabled: false`. This is deliberate: a label in a JSON file is not an installed agent.

## Departments

| Department | Agents |
|---|---:|
| Executive and creative | 4 |
| Engineering and infrastructure | 6 |
| Visual production and CGI | 13 |
| Editing and rendering | 5 |
| Audio | 3 |
| Quality and reliability | 4 |
| **Total** | **35** |

## Execution contract

1. Executive Director receives the brief and locks constraints.
2. Creative Director and Storytelling produce the concept and script.
3. Production Planner and Storyboard Artist produce the shot plan.
4. Visual specialists create assets and shots using Blender/Three.js and approved tools.
5. Audio and post-production specialists create narration, sound, edit, grade, and master.
6. Automated tests check technical media properties; the Cinematic Quality Inspector reviews visual evidence.
7. Deliver MP4 plus metadata, logs, QC report, and contact sheet for user review.

## Safety and cost rules

- Rp0 by default. Only free/open-source software and genuinely free quotas.
- No paid trial, subscription, or credit spend without explicit approval.
- No secrets in source control or chat.
- No automatic public upload or publishing.
- A pipeline pass is not a visual-quality pass. Final approval stays with the user.

See [manifest.json](./manifest.json) for agent IDs, responsibilities, departments, and policy settings.
