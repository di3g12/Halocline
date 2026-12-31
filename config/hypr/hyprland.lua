-- loads Halocline, then your own changes. Put edits in user.lua, not here.
local dir = os.getenv("HOME") .. "/.config/hypr/"
dofile(dir .. "halocline.lua")
for _, name in ipairs({ "gpu.lua", "user.lua" }) do
    local f = io.open(dir .. name)
    if f then f:close(); dofile(dir .. name) end
end
