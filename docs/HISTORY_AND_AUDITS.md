# Extended Pickup Icons Range — Technical History & Audits

Consolidated summary of prior development audits (2026-11-01 to 2026-12-31). Individual per-version review logs were consolidated here to keep the repository tidy.

## 1. Release Milestones
- **2.4.0**: Switched to game-extracted icons baked into patch textures (`chef.bitmap`), resolution scaling, and `-- HD2-Keep-On-Crash: yes` so a single skipped call never disables the addon.
- **2.5.0**: Added last-death skull marker (preferring own sample container position, cleared within 4 m) and network local-player health confirmation (`src/local_player.lua`).
- **2.6.0**: Migrated to native Chef 1.4.0 folded options (`epir.*` keys), added fixed mission Hellbomb 15-second estimated countdown (`src/hellbomb_warning.lua`), and vehicle/object despawn guards.
- **2.6.1**: Replaced rectangle-drawn resupply crate with baked texture, reduced repeated unit/mesh/box queries (4-frame rest caching, 40-marker priority order: death > vehicles/Hellbombs > nearest), and moved to `chef.own_log('ExtendedPickupIcons')`.
- **2.6.2**: Added `-- HD2-Requires: chef-shared-loader >= 1.4.0` so Boot Mod Loader 0.13.4+ delegates cleanly to Chef. Verified Arsenal "imported 1/1 but missing" reports stem from shared Library / existing UUID replacement rather than invalid ZIP/manifest packaging.
- **2.7.0 (2026-12-31)**:
  - Fixed MDL3.6 + Chef Hand-off failure: non-Chef premature execution previously cached an inactive `_G.ExtendedPickupIconsRange` table before Chef loaded. Entry now validates `CHEF.call_kind`/`CHEF.camera` before touching globals and registers `_G[MOD_KEY]` only after `install()` succeeds.
  - Added Update 8.0.0 (`26926980`) and Hotfix 8.0.1 (`27243501`) build identifiers to `local_player.lua` and `hellbomb_warning.lua` after verifying `generated.network_config` (`PLAYER`/`AVATAR` fields unchanged) and `hellbomb.state_machine` (byte-identical).
  - Enabled dynamic `Network.object_info` schema validation on future/unverified builds in `local_player.lua`, with automatic fallback to `legacy` camera mode if a future major update changes required fields.

## 2. Key Technical Findings & Design Constraints
- **Loader Policy**: Live Steam build (PUC Lua 5.1, no FFI) + **Chef Shared Loader 1.4.0+** only. Boot Mod Loader and MDL3 + Chef Hand-off coexist via `-- HD2-Requires` and clean entry guards. HellForge / Bingus v20 runs a separate offline pre-EAC LuaJIT build (`25480438`) with its own launcher/SDK and is intentionally unsupported.
- **Vehicle Destruction (`wrecked`)**: Health is not read from network for arbitrary vehicles; destruction is inferred from weapon-arm units (`arms` group) disappearing or moving > `0.6 m` from the `mount` node (read in the same frame via `READ_TOGETHER`). `Unit.has_node` is queried only after a vehicle has been stationary for `3 s` (`VEHICLE_PARKED_S`). Exosuits omit the arm-offset check because their arms move.
- **Hellbombs**:
  - `hellbomb_defunct` (`861e970f512b7bed`): map-placed unexploded bombs; terminal all-mesh-hidden rule (`Unit.box` zero extents).
  - `hellbomb` (`c6a87c428fd3c7a3`): fixed mission call-in Hellbomb; `reversible_visibility = true`, `mission_only = true`. Layer 2 `top_retracted (1) -> top_extend (0)` starts the estimated 15 s warning (5 s deploy clip + 10 s fuse), gated strictly to verified build hashes (`VERIFIED_BUILDS`) for crash safety.
  - `bomb_backpack` (`9ace8638421abc8e`) and `hellbomb_prop` (`f195ffb780ee43b7`) are deliberately excluded.
- **Deliberately Excluded Features**: Icon grouping/counters, medals & Super Credits (handled by separate `mods/medal-credit-markers`), blue icon outlines, separate map-open distance, ADS teammate nametag hiding, dropped weapons/equipment.
