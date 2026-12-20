-- tools/auto_playtest.lua
-- Headless mGBA playtester for One Piece GBA.
--
-- Reads configuration from environment variables (set by the overnight workflow):
--   AUTO_PLAYTEST_ROM   - path to the .gba/.elf to load
--   AUTO_PLAYTEST_ADDR  - RAM address of g_auto_playtest_telemetry (arm-none-eabi-nm)
--   AUTO_PLAYTEST_ZONE  - target zone id for assertions (e.g. 1 = FMI_Z1)
--   AUTO_PLAYTEST_FRAMES- max frames to run (default 300)
--   AUTO_PLAYTEST_OUT   - output log path (default tmp_playtest/playtest.log)
--
-- Struct layout (C++, int = 4 bytes each):
--   +0  zone_id  int
--   +4  wx       int   (world X)
--   +8  wy       int   (world Y; down/south increases)
--   +12 can_move int   (1 if Luffy moved this frame)
--   +16 tick     int
--
-- Writes a frame CSV log to AUTO_PLAYTEST_OUT and attempts to save a screenshot
-- each frame into the same directory (gui.savescreenshot is best-effort).

local function env(name, def)
    local v = os.getenv(name)
    if v == nil or v == "" then return def end
    return v
end

local rom        = env("AUTO_PLAYTEST_ROM", "")
local addr       = tonumber(env("AUTO_PLAYTEST_ADDR", "0"), 16)
local zone       = tonumber(env("AUTO_PLAYTEST_ZONE", "0"))
local max_frames = tonumber(env("AUTO_PLAYTEST_FRAMES", "300"))
local out_path   = env("AUTO_PLAYTEST_OUT", "tmp_playtest/playtest.log")

local OFF_ZONE = 0
local OFF_WX   = 4
local OFF_WY   = 8
local OFF_MOVE = 12
local OFF_TICK = 16

-- Best-effort directory creation for screenshots.
local out_dir = env("AUTO_PLAYTEST_DIR", "tmp_playtest")
local function ensure_dir(path)
    local ok = os.execute(string.format("mkdir -p %s", path))
    return ok == 0 or ok == true
end
ensure_dir(out_dir)

local log = io.open(out_path, "w")
if not log then
    print("[auto_playtest] ERROR: cannot open log " .. out_path)
    return
end

log:write(string.format("frame,tick,zone_id,wx,wy,can_move,input\n"))

local function read_field(off)
    if not addr or addr == 0 then return nil end
    local ok, val = pcall(function() return memory.read_s32_le(addr + off) end)
    if not ok then return nil end
    return val
end

local function read_telemetry()
    local z = read_field(OFF_ZONE)
    local wx = read_field(OFF_WX)
    local wy = read_field(OFF_WY)
    local mv = read_field(OFF_MOVE)
    local tk = read_field(OFF_TICK)
    return z, wx, wy, mv, tk
end

local function press(dir)
    local keys = {}
    if dir == "up"    then keys.up = true
    elseif dir == "down" then keys.down = true
    elseif dir == "left" then keys.left = true
    elseif dir == "right" then keys.right = true
    elseif dir == "none" then keys = {}
    end
    pcall(function() joypad.set(keys) end)
end

local function screenshot(frame)
    local path = string.format("%s/frame_%05d.png", out_dir, frame)
    local ok, err = pcall(function() gui.savescreenshot(path) end)
    if not ok then
        -- Headless mGBA may not expose gui.savescreenshot; ignore.
    end
    return ok
end

-- Zone-specific movement test.
-- FMI_Z1: spawn at bottom gate (0, 440); hold DOWN to exit south -> wy increases.
local function zone_assertions(z, frames)
    local results = {}
    if z == 1 then
        local first_wy, last_wy = nil, nil
        local first_frame, last_frame = nil, nil
        for _, f in ipairs(frames) do
            if f.wy ~= nil then
                if not first_wy then first_wy = f.wy; first_frame = f.frame end
                last_wy = f.wy; last_frame = f.frame
            end
        end
        local moved_south = false
        local delta = 0
        if first_wy and last_wy then
            delta = last_wy - first_wy
            moved_south = delta > 0
        end
        table.insert(results, {
            name = "FMI_Z1 gate exit moves south (wy increases)",
            pass = moved_south,
            detail = string.format("wy %d -> %d (delta %+d, frames %d..%d)",
                first_wy or -1, last_wy or -1, delta, first_frame or -1, last_frame or -1)
        })
    end
    return results
end

local frames = {}
local initial = read_telemetry()
log:write(string.format("INITIAL zone_id=%s wx=%s wy=%s can_move=%s tick=%s\n",
    tostring(initial and initial[1] or "?"),
    tostring(initial and initial[2] or "?"),
    tostring(initial and initial[3] or "?"),
    tostring(initial and initial[4] or "?"),
    tostring(initial and initial[5] or "?")))

-- Movement test: hold DOWN to attempt a southward exit.
press("down")
local start_frame = 1
for frame = 1, max_frames do
    emu.frameadvance()
    local z, wx, wy, mv, tk = read_telemetry()
    table.insert(frames, {frame=frame, tick=tk, zone_id=z, wx=wx, wy=wy, can_move=mv, input="down"})
    log:write(string.format("%d,%s,%s,%s,%s,%s,down\n",
        frame, tostring(tk or ""), tostring(z or ""),
        tostring(wx or ""), tostring(wy or ""), tostring(mv or "")))
    screenshot(frame)
end
press("none")

local assertions = zone_assertions(zone, frames)
log:write("\n-- ASSERTIONS --\n")
local all_pass = true
for _, a in ipairs(assertions) do
    all_pass = all_pass and a.pass
    log:write(string.format("[%s] %s: %s\n", a.pass and "PASS" or "FAIL", a.name, a.detail))
end
log:write(string.format("OVERALL %s\n", all_pass and "PASS" or "FAIL"))

log:close()
print("[auto_playtest] complete. log=" .. out_path .. " overall=" .. (all_pass and "PASS" or "FAIL"))
