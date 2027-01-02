| Tool | Setting value | Version range | Exact pin | Install, lockfile already holds it | Frozen install, lockfile already holds it |
| --- | --- | --- | --- | --- | --- |
| npm 10.9.11 | `7` | **installed it** | **installed it** | **installed it** | **installed it** |
| npm 11.21.3 | `7` | held | refused | **installed it** | **installed it** |
| npm 12.2.3 | `7` | held | refused | **installed it** | **installed it** |
| pnpm 10.34.10 | `10080` | held | refused | **installed it** | **installed it** |
| pnpm 11.1.2 | `10080` | held | refused | **installed it** | **installed it** |
| pnpm 11.1.3 | `10080` | held | refused | refused | refused |
| pnpm 12.31.0 | `10080` | held | refused | refused | refused |
| yarn 4.10.3 | `"7d"` | **installed it** | **installed it** | **installed it** | **installed it** |
| yarn 4.10.3 | `10080` | held | refused | **installed it** | **installed it** |
| yarn 4.19.0 | `"7d"` | held | refused | **installed it** | **installed it** |
| bun 1.5.0 | `604800` | held | refused | **installed it** | **installed it** |

| Tool | Flag, version range | Flag, exact pin | Environment variable |
| --- | --- | --- | --- |
| pip 24.0 | error, no such option | error, no such option | **installed it** |
| pip 25.3 | error, no such option | error, no such option | **installed it** |
| pip 26.3.1 | held | refused | held |
| uv 0.14.0 | held | refused | held |

| uv 0.14.0 project command, cooldown on, lockfile already holds it | Result |
| --- | --- |
| `uv sync` | held |
| `uv sync --frozen` | **installed it** |
| `uv sync --locked` | refused |
