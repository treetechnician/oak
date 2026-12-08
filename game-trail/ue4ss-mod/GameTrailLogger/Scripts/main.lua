--[[
  GameTrailLogger 0.1.1 - Game Input Trail decision logger (option E, step 4)
  Star Trek: Voyager - Across the Unknown, UE4SS 4.0 experimental, under Proton.

  Writes one line per meaningful game event to ue4ss/game-trail-events.log:
      <UTC time> TAB <category> TAB <detail>
  The Game Input Trail recorder reads this file and adds each line to the session record.

  It only LISTENS. Hooks observe the game's own functions as they run; the only calls it makes are the
  game's read-only "Get..." functions on outcome notices (room type, upgrade level, combat result).
  It never changes, blocks or triggers anything in the game.

  Verified in probe runs 3-5 (5 Dec 2026): point-of-interest choices, crew reports (text), dialogue
  lines and offered choices, away-mission results, autosave/manual save, arrivals, combat, building,
  research, crew conditions, waiting.
  Unverified until the first logged session: the chosen dialogue option's text (matched by node ID,
  with the last highlighted option as fallback), the option chosen on crew reports, room type and
  upgrade level, combat won/ambush, research item name.
--]]

local VERSION = "0.1.1"

-- Settings
local LOG_DIALOGUE_LINES = false   -- true: also log every spoken dialogue line (many lines per conversation)

-- Code tables, taken from the game's own definitions (UE4SS object dump, 5 Dec 2026)
local ROOM = {
    [0] = "None",
    [1] = "Cargo Bay",
    [2] = "Sickbay",
    [3] = "Hydroponics Bay",
    [4] = "Holodeck",
    [5] = "Main Deflector",
    [6] = "Science Laboratory",
    [7] = "Ruined Room",
    [8] = "Crew Quarters",
    [9] = "Bridge",
    [10] = "Transporter Room",
    [11] = "Shuttlebay",
    [12] = "Aeroshuttle Bay",
    [13] = "Astrometrics Laboratory",
    [14] = "Main Engineering",
    [15] = "Mess Hall",
    [16] = "Torpedo Launch Bay",
    [17] = "Engineering Offices",
    [18] = "Workshop",
    [19] = "Life Support",
    [20] = "Battery Compartment",
    [21] = "Turbo Shaft",
    [22] = "Spare Warp Core",
    [23] = "Tactical Scanner And Sensor Array",
    [24] = "Enlisted Quarter",
    [25] = "Officers Quarter",
    [26] = "Cloaking Device",
    [27] = "Phaser Array",
    [28] = "Disruptor Array",
    [29] = "Tractor Beam",
    [30] = "Spatial Charge Launcher",
    [31] = "Security Complex",
    [32] = "Regeneration Alcove",
    [33] = "Neuro Electric Field Generator",
    [34] = "Automated Regeneration Unit Facility",
    [35] = "Borg Shield Matrix",
    [36] = "Energy Beam Weaponry",
    [37] = "Large Cargo Bay",
    [38] = "Large Battery Compartment",
    [39] = "Large Hydroponics Bay",
    [40] = "Tutorial Astrometrics Laboratory",
    [41] = "Tutorial Sickbay",
    [42] = "Tutorial Science Laboratory",
    [43] = "Tutorial Workshop",
    [44] = "Shield Generator Compartment",
    [45] = "Borg Maturation Chamber",
    [46] = "Bio Lab",
    [47] = "Energy Dissipator Control Room",
    [48] = "Waste Deassembler",
    [49] = "Observation Lounge",
    [50] = "Metaphasic Shield Room",
}
local CONDITION = {
    [0] = "None",
    [1] = "Sick",
    [2] = "Gravely Sick",
    [3] = "Injured",
    [4] = "Severely Injured",
    [5] = "Quarterless",
    [6] = "Unavailable",
    [7] = "Recruited",
    [8] = "Dead",
    [9] = "Left Behind",
    [10] = "Preoccupied",
    [11] = "Fatigued",
}
local GRADE = {
    [0] = "Excellent",
    [1] = "Good",
    [2] = "Average",
    [3] = "Bad",
    [4] = "Terrible",
    [5] = "None",
}

---------------------------------------------------------------- output
local f = io.open("ue4ss/game-trail-events.log", "a") or io.open("game-trail-events.log", "a")

local function now() return os.date("!%Y-%m-%dT%H:%M:%SZ") end

local function try(fn) local ok, v = pcall(fn) if ok then return v end return nil end

local function clean(s)
    if s == nil then return "" end
    s = tostring(s)
    s = s:gsub("<[^>]*>", "")                       -- rich-text tags and icons
    s = s:gsub("%[{AttributeName}%]", "")           -- placeholder the game fills with an icon
    s = s:gsub("%[{([^}]*)}%]", "[%1]")             -- [{Shuttle}] -> [Shuttle]
    s = s:gsub("[\r\n\t]+", " "):gsub("  +", " "):gsub(" ([%.,;:!%?])", "%1")
    return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

local function short(s, n)
    s = clean(s)
    if #s > n then return s:sub(1, n - 3) .. "..." end
    return s
end

-- FText / FName / FString / UObject -> plain text
local function text(v)
    if v == nil then return "" end
    local t = type(v)
    if t ~= "userdata" and t ~= "table" then return tostring(v) end
    local s = try(function() return v:ToString() end)
    if s ~= nil then return tostring(s) end
    return ""
end

local function person(id)
    id = text(id)
    if id == "" or id == "None" then return "" end
    return (id:gsub("^Char_", ""):gsub("_", " "))
end

local crew = nil   -- pending crew-condition group {t, cond, cured, n}
local function flush_crew()
    if crew and f then
        local what = (CONDITION[crew.cond] or ("condition " .. tostring(crew.cond)))
        f:write(crew.t, "\tCREW\t", crew.n, " crew ", crew.cured and "no longer " or "", what, "\n")
        f:flush()
    end
    crew = nil
end

local function emit(category, detail)
    if not f then return end
    flush_crew()
    f:write(now(), "\t", category, "\t", clean(detail), "\n")
    f:flush()
end

local function get(p) return try(function() return p:get() end) end

---------------------------------------------------------------- state
local poi_options = {}        -- options shown on the current point-of-interest screen
local report_text = nil       -- crew report text waiting for its officer
local offered, offered_seen = {}, {}   -- dialogue options offered since the last choice
local choice_text = {}        -- dialogue choice widget name -> its text
local last_highlight = nil    -- text of the dialogue option most recently highlighted
local last_line = nil         -- last dialogue line shown (speaker: text)
local away_chance = nil       -- success chance of the current away-mission crew
local autosave_source = nil   -- quest line that asked for the next autosave

local function reset_offered() offered, offered_seen, last_highlight = {}, {}, nil end

local function window_kind(cls)
    if cls:find("AwayMission") then return "away mission" end
    if cls:find("Sector") then return "sector" end
    if cls:find("SideView") then return "ship" end
    if cls:find("Intro") then return "intro" end
    return "bridge"
end

local function classname(self)
    return try(function() return self:get():GetClass():GetFName():ToString() end) or "?"
end

---------------------------------------------------------------- handlers: point-of-interest events
local POI = {}
function POI.OnInitialized(self) poi_options = {} end
function POI.OnOpened(self, EventObj)
    local ev = get(EventObj)
    local header = text(try(function() return ev.EventHeader end))
    if header == "" then header = "(untitled event)" end
    emit("EVENT", header .. (#poi_options > 0 and (" | options: " .. table.concat(poi_options, " / ")) or ""))
    poi_options = {}
end
function POI.OnChoiceResult(self, EventInstance, ResultData)
    local inst, rd = get(EventInstance), get(ResultData)
    local opt = try(function() return inst.CurrentSelectedOption end)
    local event = text(try(function() return opt.Parent.EventHeader end))
    local chose = text(try(function() return opt.OptionDescription end))
    local result = text(try(function() return rd.Result.OptionResultText end))
    local grade = GRADE[try(function() return rd.ResultType end)] or "?"
    local hero = person(try(function() return rd.HeroWithResult end))
    local xp = try(function() return rd.ExperienceAwarded end)
    emit("DECISION", event .. " | chose: " .. clean(chose) .. " | result: " .. clean(result) .. " | grade: " .. grade
        .. (hero ~= "" and (" | crew: " .. hero) or "") .. (xp and (" | XP " .. tostring(xp)) or ""))
end

local POI_OPTION = {}
function POI_OPTION.OnSetup(self, Option)
    local d = clean(text(try(function() return get(Option).OptionDescription end)))
    if d == "{ExternalText}" then d = "(text supplied by the game at run time)" end
    if d ~= "" then poi_options[#poi_options + 1] = d end
end

---------------------------------------------------------------- handlers: crew reports ("Captain, ...")
local REPORT = {}
function REPORT.SetDilemmaText(self, Text) report_text = text(get(Text)) end
function REPORT.SetHero(self, Hero)
    emit("CREW REPORT", person(get(Hero)) .. ": " .. (report_text or ""))
    report_text = nil
end
function REPORT.OnChoiceButtonClicked(self, ChoiceID)   -- unverified: may not fire (native call)
    emit("CREW REPORT CHOICE", "option " .. tostring(get(ChoiceID)))
end

---------------------------------------------------------------- handlers: dialogue
local CHOICE = {}
function CHOICE.SetContent(self, InChoiceText)
    local t = clean(text(get(InChoiceText)))
    if t == "" then return end
    local name = try(function() return self:get():GetFullName() end)
    if name then choice_text[name] = t end
    if not offered_seen[t] then
        offered_seen[t] = true; offered[#offered + 1] = t
        emit("DIALOGUE OFFERED", t)          -- 0.3.0: each option as it appears, before the choice
    end
end
function CHOICE.OnHoveredChoice(self)
    local name = try(function() return self:get():GetFullName() end)
    last_highlight = (name and choice_text[name]) or clean(text(try(function() return self:get().TargetChoiceText end)))
end

local function same_guid(a, b)
    return try(function() return a.A == b.A and a.B == b.B and a.C == b.C and a.D == b.D end) == true
end

local DIALOGUE = {}
function DIALOGUE.ShowDialogue(self, Speaker, Character, Line)
    local who, said = person(get(Speaker)), clean(text(get(Line)))
    if said == "" then return end
    last_line = (who ~= "" and (who .. ": ") or "") .. said
    if LOG_DIALOGUE_LINES then emit("DIALOGUE LINE", last_line) end
end
function DIALOGUE.OnOptionSelected(self, SelectionGUID)
    local win, sel = get(self), get(SelectionGUID)
    local chosen, how = nil, nil
    -- 1. match the selected node ID against the window's offered nodes, then read that button's text
    -- ChoiceNodes is a map: choice index (0-based) -> dialogue node. Find the node with the selected ID, then the
    -- choice button at that index (Choices is 1-based in Lua).
    pcall(function()
        local idx = nil
        win.ChoiceNodes:ForEach(function(key, value)
            if idx == nil and same_guid(value:get().NodeGuid, sel) then idx = key:get() end
        end)
        if idx ~= nil then
            win.Choices:ForEach(function(i, el)
                if i == idx + 1 then chosen = clean(text(el:get().TargetChoiceText)) end
            end)
        end
    end)
    if chosen and chosen ~= "" then
        how = "matched"
        if last_highlight and last_highlight ~= "" and last_highlight ~= chosen then
            how = "matched; last highlighted was: " .. last_highlight
        end
    elseif last_highlight and last_highlight ~= "" then chosen, how = last_highlight, "last highlighted"
    else chosen, how = "(not resolved)", "none" end
    emit("DIALOGUE CHOICE", window_kind(classname(self)) .. " | chose: " .. chosen .. " [" .. how .. "]"
        .. (#offered > 0 and (" | offered: " .. table.concat(offered, " / ")) or "")
        .. (last_line and (" | after: " .. short(last_line, 160)) or ""))
    reset_offered()
    last_line = nil
end

local AWAY = {}
function AWAY.OnHeroesSelected(self, Chance) away_chance = try(function() return get(Chance) end) end
function AWAY.OnSuccessFailure(self, Success, Outcome)
    local ok = get(Success)
    local pct = (type(away_chance) == "number") and string.format(" (success chance %d%%)", math.floor(away_chance * 100 + 0.5)) or ""
    emit("AWAY MISSION", (ok and "success" or "failure") .. pct .. " | " .. short(text(get(Outcome)), 400))
end

---------------------------------------------------------------- handlers: saves
local SAVE = {}
function SAVE.StartDisplay(self, IsAuto)
    local auto = get(IsAuto)
    if auto == false then
        emit("SAVE", "manual save")
    else
        emit("SAVE", "autosave" .. (autosave_source and (" (requested by " .. autosave_source .. ")") or ""))
    end
    autosave_source = nil
end

---------------------------------------------------------------- Blueprint hooks, registered when each screen first appears
local WATCH = {
    STVPOIMultipleChoiceWidget        = POI,
    STVPOIEventSelectableOptionButton = POI_OPTION,
    STVMultipleChoiceWidget           = REPORT,
    STVDialogueChoice                 = CHOICE,
    STVDialogueWindow                 = DIALOGUE,
    STVDialogueWindow_AwayMission     = AWAY,
    STVSavegameNotificationWidget     = SAVE,
}

local hooked = {}
local function hook(path, handler)
    if hooked[path] then return end
    hooked[path] = true
    local ok, err = pcall(function()
        RegisterHook(path, function(self, ...)
            local args = table.pack(...)
            local ok2, e2 = pcall(handler, self, table.unpack(args, 1, args.n))
            if not ok2 then emit("LOGGER NOTE", "handler error in " .. path:match("[^.]+$") .. ": " .. tostring(e2)) end
        end)
    end)
    if not ok then emit("LOGGER NOTE", "could not hook " .. path .. ": " .. tostring(err)) end
end

local done_class = {}
local function hook_screen(obj, handlers)
    local cls = try(function() return obj:GetClass() end)
    local depth = 0
    while cls and depth < 6 do
        local path = try(function() return cls:GetFullName():gsub("^%S+ ", "") end)
        if not path or not path:find("^/Game/") then break end       -- stop at the game's C++ classes
        local key = path .. "|" .. tostring(handlers)
        if done_class[key] then break end
        done_class[key] = true
        local names = {}
        pcall(function() cls:ForEachFunction(function(fn) names[fn:GetFName():ToString()] = true end) end)
        for name, handler in pairs(handlers) do
            if names[name] then hook(path .. ":" .. name, handler) end
        end
        cls = try(function() return cls:GetSuperStruct() end)
        depth = depth + 1
    end
end

for base, handlers in pairs(WATCH) do
    local ok, err = pcall(function()
        NotifyOnNewObject("/Script/STVoyager." .. base, function(obj) pcall(hook_screen, obj, handlers) end)
    end)
    if not ok then emit("LOGGER NOTE", "could not watch " .. base .. ": " .. tostring(err)) end
end

---------------------------------------------------------------- native hooks (outcome notices; verified)
local S = "/Script/STVoyager."

local function place(fullname)
    local bp = tostring(fullname or ""):match("PersistentLevel%.([%w_]+)_C_%d+") or ""
    local class = bp:match("Planet_Class(%u)")
    if class then return "planet (class " .. class .. ")" end
    bp = bp:gsub("^BP_", ""):gsub("^STV", ""):gsub("^CustomPOILocation_", ""):gsub("^Generic", ""):gsub("POI$", "")
    bp = bp:gsub("(%l)(%u)", "%1 %2"):gsub("_", " ")
    return bp:lower()
end

hook(S .. "STVSectorSummarySubsystem:OnArrivedAtPOI", function(self, Payload)
    local p = get(Payload)
    local name = try(function() return p:GetFullName() end)
    local id = text(try(function() return p:GetEventId() end))
    emit("ARRIVED", place(name) .. ((id ~= "" and id ~= "None") and (" | event " .. id) or ""))
end)
hook(S .. "STVSectorSummarySubsystem:OnBuildingCompleted", function(self, Payload)
    local p = get(Payload)
    local room = try(function() return p:GetRoomType() end)
    local level = try(function() return p:GetUpgradeLevel() end)
    emit("BUILDING", "completed: " .. (ROOM[room] or ("room type " .. tostring(room)))
        .. (level and (" | level " .. tostring(level)) or ""))
end)
hook(S .. "STVSectorSummarySubsystem:OnCombatFinished", function(self, Payload)
    local p = get(Payload)
    local won = try(function() return p:GetPlayerWon() end)
    local ambush = try(function() return p:GetWasAmbush() end)
    emit("COMBAT", "finished" .. (won == nil and "" or (won and " | won" or " | lost")) .. (ambush and " | ambush" or ""))
end)
hook(S .. "STVSectorSummarySubsystem:OnResearchCompleted", function(self, Payload)
    local p = get(Payload)
    local tag = text(try(function() return p.ResearchID.Tag.TagName end))
    local tree, item = tag:match("^Tech%.(%w+)%..-([%w_]+)$")
    local name = item and (tree .. ": " .. item:gsub("(%l)(%u)", "%1 %2"):gsub("(%a)(%d)", "%1 %2")) or tag
    emit("RESEARCH", "completed" .. (tag ~= "" and tag ~= "None" and (": " .. name .. " (" .. tag .. ")") or ""))
end)
hook(S .. "STVSectorSummarySubsystem:OnCrewConditionChanged", function(self, Payload)
    local p = get(Payload)
    local cond = try(function() return p.Condition end)
    local cured = try(function() return p.bIsCured end) == true
    local t = now()
    if crew and crew.t == t and crew.cond == cond and crew.cured == cured then
        crew.n = crew.n + 1
    else
        flush_crew()
        crew = { t = t, cond = cond, cured = cured, n = 1 }
    end
end)
hook(S .. "STVJourneySubsystem:OnPlayerDeclaredWait", function(self, Cycles)
    emit("WAIT", tostring(get(Cycles)) .. " cycle(s)")
end)
hook(S .. "STVBlueprintableQuestLine:TriggerAutoSavegame", function(self)
    local q = classname(self):gsub("^BPQL_", ""):gsub("_C$", ""):gsub("_", " ")
    autosave_source = q
end)
hook(S .. "STVMultipleChoiceEventInstance:OnChoiceMade", function(self, Widget, ChoiceID)   -- unverified
    emit("CREW REPORT CHOICE", "option " .. tostring(get(ChoiceID)))
end)

emit("LOGGER START", "GameTrailLogger " .. VERSION)
print("[GameTrailLogger] " .. VERSION .. " started\n")
