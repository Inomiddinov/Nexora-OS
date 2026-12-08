hl.monitor({output="", mode="preferred", position="auto", scale="auto"})
hl.config({
    general={layout="dwindle", gaps_in=4, gaps_out=10, border_size=2,
        col={active_border="rgba(84cfb9ff)", inactive_border="rgba(375358bb)"}},
    decoration={rounding=12, blur={enabled=true, size=3, passes=1}, shadow={enabled=false}},
    animations={enabled=true}, input={touchpad={natural_scroll=true}},
    gestures={workspace_swipe_touch=true},
    misc={disable_hyprland_logo=true, disable_splash_rendering=true}
})
hl.gesture({fingers=3, direction="horizontal", action="workspace"})
local function command(key, shell)
    hl.bind(key, hl.dsp.exec_cmd(shell))
end
command("SUPER + Return", "foot")
command("SUPER + Space", "nexora-action launcher")
command("SUPER + E", "thunar")
command("SUPER + comma", "nexora control-center")
command("SUPER + V", "nexora-action clipboard")
command("SUPER + Escape", "nexora power")
command("SUPER + Tab", "nexora overview")
command("SUPER + L", "nexora-action lock")
command("Print", "nexora-action screenshot")
command("SUPER + Print", "nexora-action record")
command("XF86AudioRaiseVolume", "wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+")
command("XF86AudioLowerVolume", "wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-")
command("XF86AudioMute", "wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle")
command("XF86MonBrightnessUp", "brightnessctl set 5%+")
command("XF86MonBrightnessDown", "brightnessctl set 5%-")
command("XF86AudioPlay", "playerctl play-pause")
hl.bind("SUPER + Q", hl.dsp.window.close())
hl.bind("SUPER + F", hl.dsp.window.fullscreen({mode="fullscreen"}))
hl.bind("SUPER + SHIFT + Space", hl.dsp.window.float({action="toggle"}))
hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), {mouse=true})
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), {mouse=true})
for i=1,9 do
    hl.bind("SUPER + "..i, hl.dsp.focus({workspace=i}))
    hl.bind("SUPER + SHIFT + "..i, hl.dsp.window.move({workspace=i}))
end
hl.on("hyprland.start", function() hl.exec_cmd("nexora-session start") end)
local actions = {browser="firefox", files="thunar", terminal="foot", settings="nexora control-center",
                 keyboard="nexora-action keyboard", screenshot="nexora-action screenshot"}
local config = os.getenv("XDG_CONFIG_HOME") or (os.getenv("HOME") .. "/.config")
local shortcuts = io.open(config .. "/nexora/shortcuts","r")
if shortcuts then
    for line in shortcuts:lines() do
        local action, key = line:match("^(%a+) ([A-Z])$")
        if action and actions[action] then command("SUPER + ALT + " .. key, actions[action]) end
    end
    shortcuts:close()
end
hl.on("config.reloaded",function() hl.exec_cmd("nexora-session reload") end)
