--[[
  GameTrailProbe 0.2.2 - discovery only (Game Input Trail, option E, step 3)
  Only LISTENS: never calls, changes or blocks a game function.
  Log: ue4ss/game-trail-probe.log (UTC time, function, parameters as text)

  0.1 result: the game's own code calls its decision functions directly, which
  bypasses the native hook point, so only outcome notices were seen. 0.2 adds:
    * hooks on the Blueprint (game-script) versions of the decision screens,
      registered when each screen is first created (they aren't loaded at start)
    * readable detail for point-of-interest choices and outcome notices
--]]

local f = io.open("ue4ss/game-trail-probe.log", "a") or io.open("game-trail-probe.log", "a")
local function write(line)
    if not f then return end
    f:write(os.date("!%Y-%m-%dT%H:%M:%SZ"), "\t", line, "\n")
    f:flush()
end

local function try(fn) local ok, v = pcall(fn) if ok then return v end return nil end
local function txt(v)
    if v == nil then return "nil" end
    local t = type(v)
    if t ~= "userdata" and t ~= "table" then return tostring(v) end
    local s = try(function() return v:ToString() end)
    if s ~= nil then return '"' .. tostring(s) .. '"' end
    s = try(function() return v:GetFullName() end)
    if s ~= nil then return tostring(s) end
    return "<struct>"
end
local function str(p)
    if p == nil then return "nil" end
    local v = try(function() return p:get() end)
    return txt(v)
end
local function ctxname(self)
    return try(function() return self:get():GetClass():GetFName():ToString() end) or "?"
end

-- Per-function line cap so a busy function can't flood the log.
local count, CAP = {}, 150
local function capped(key)
    count[key] = (count[key] or 0) + 1
    if count[key] == CAP then write("CAP REACHED " .. key .. " (further calls not logged)") end
    return count[key] > CAP
end

local hooked, failed, done = 0, 0, {}
local function probe(fn, detail)
    if done[fn] then return end
    done[fn] = true
    local ok, err = pcall(function()
        RegisterHook(fn, function(self, ...)
            local short = fn:gsub("^/Script/", ""):gsub("^/Game/.-%.", "")
            if capped(short) then return end
            local args = table.pack(...)
            local parts = {}
            for i = 1, args.n do parts[#parts + 1] = str(args[i]) end
            local extra = detail and try(function() return detail(self, table.unpack(args, 1, args.n)) end) or nil
            write(short .. "\t[" .. ctxname(self) .. "]\t" .. table.concat(parts, " | ")
                  .. (extra and ("\t" .. extra) or ""))
        end)
    end)
    if ok then hooked = hooked + 1 else failed = failed + 1; write("HOOK FAILED " .. fn .. " : " .. tostring(err)) end
end

---------------------------------------------------------------- detail readers
local function poiChoice(self, EventInstance, ResultData)
    local inst = EventInstance:get()
    local opt = inst.CurrentSelectedOption
    local rd = ResultData:get()
    local res = rd.Result
    return "EVENT=" .. txt(try(function() return opt.Parent.EventHeader end))
        .. " | CHOSE=" .. txt(try(function() return opt.OptionDescription end))
        .. " | RESULT=" .. txt(try(function() return res.OptionResultText end))
        .. " | TYPE=" .. txt(try(function() return rd.ResultType end))
        .. " | HERO=" .. txt(try(function() return rd.HeroWithResult end))
        .. " | XP=" .. txt(try(function() return rd.ExperienceAwarded end))
end
local function crewDetail(self, Payload)
    local p = Payload:get()
    return "crew=" .. txt(try(function() return p.CrewMemberId end))
        .. " condition=" .. txt(try(function() return p.Condition end))
        .. " cured=" .. txt(try(function() return p.bIsCured end))
end
local function researchDetail(self, Payload)
    local p = Payload:get()
    return "research=" .. txt(try(function() return p.ResearchID.TagName end))
end

---------------------------------------------------------------- native hooks (0.1 set that fired)
local S = "/Script/STVoyager."
probe(S .. "STVSectorSummarySubsystem:OnArrivedAtPOI")
probe(S .. "STVSectorSummarySubsystem:OnBuildingCompleted")
probe(S .. "STVSectorSummarySubsystem:OnCombatFinished")
probe(S .. "STVSectorSummarySubsystem:OnCrewConditionChanged", crewDetail)
probe(S .. "STVSectorSummarySubsystem:OnResearchCompleted", researchDetail)

-- 0.2.2: saving, loading and deleting saves; building; travel (native, may not fire)
for _, fn in ipairs({
    "STVPlayerController:SaveGameSave", "STVPlayerController:SaveGameLoad",
    "STVUISubsystem:DisplaySavegameNotification", "STVSavegameNotificationWidget:StartDisplay",
    "STVBlueprintableQuestLine:TriggerAutoSavegame", "STVJourneySubsystem:AddAutoSaveGameEvent",
    "STVLoadSectorSaveWindow:ClickedSectorSaveButton", "STVLoadSectorSaveWindow:DeleteAllSavegames",
    "STVLoadSectorSaveWindow:TryDeleteCurrentProfile", "STVLoadSectorSaveWindow:OnSaveSlotsChanged",
    "STVPauseMenu:OnSaveSlotsChanged", "STVMainMenu:OnSaveSlotsChanged", "STVGameInstance:TryStartNewGame",
    "STVConstructionManager:ConfirmBuild", "STVConstructionManager:SendBuildingStateChangedPayload",
    "STVJourneySubsystem:DeclareTravel", "STVJourneySubsystem:OnPlayerDeclaredWait",
    "STVDialogueSubsystem:OnBridgeDialogRowStarted", "STVDialogueSubsystem:OnBridgeDialogueClosed",
}) do probe(S .. fn) end

---------------------------------------------------------------- Blueprint screens, hooked on first creation
local SKIP = { "^Tick$", "RefreshSciencePoints", "OnResourceChanged", "SwapBarVisibility", "PopulateHeroBox",
               "SetActivatableContent", "OnPreSelectButton", "^ExecuteUbergraph", "^Get", "^Is", "^Should", "Hover", "Anim", "Cursor",
               "Scroll", "Mouse", "Focus", "^PreConstruct$", "^Construct$", "^Destruct$", "Navigation",
               "^Finished_", "Sound", "Color", "Size", "Zoom", "Slider" }
local function skip(name)
    for _, pat in ipairs(SKIP) do if name:find(pat) then return true end end
    return false
end
local DETAIL = { OnChoiceResult = poiChoice }

local seenClass = {}
local function hookClass(obj)
    local cls = try(function() return obj:GetClass() end)
    if not cls then return end
    local cpath = try(function() return cls:GetFullName():gsub("^%S+ ", "") end)
    if not cpath or seenClass[cpath] then return end
    seenClass[cpath] = true
    if not cpath:find("^/Game/") then write("SCREEN (native only) " .. cpath); return end
    write("SCREEN OPENED " .. cpath)
    local names = {}
    pcall(function()
        cls:ForEachFunction(function(fnobj)
            local n = fnobj:GetFName():ToString()
            if not skip(n) then names[#names + 1] = n end
        end)
    end)
    for _, n in ipairs(names) do probe(cpath .. ":" .. n, DETAIL[n]) end
    write("  hooked " .. #names .. " functions on " .. cpath:match("[^.]+$"))
end

local SCREENS = {
    "STVDialogueWindow", "STVDialogueChoice", "STVMultipleChoiceWidget", "STVPOIMultipleChoiceWidget",
    "STVPOIEventSelectableOptionButton", "STVSectorExitEventWidget", "STVLogEventWidget", "STVTechTreeWidget",
    "STVShuttleSelectionWidget", "STVRoomManagementV2",
    "STVLoadSectorSaveWindow", "STVPauseMenu", "STVMainMenu", "STVSavegameNotificationWidget",
    "STVSaveSlotMetaWidget", "STVConstructionPawn", "STVRoomHull", "STVRoomHullButton",
    "STVDialogueWindow_AwayMission", "STVShuttleStatusWidget",
}
for _, c in ipairs(SCREENS) do
    local ok, err = pcall(function()
        NotifyOnNewObject(S .. c, function(obj) pcall(hookClass, obj) end)
    end)
    if not ok then write("NOTIFY FAILED " .. c .. " : " .. tostring(err)) end
end

write("=== probe 0.2.2 start === native hooks: " .. hooked .. ", failed: " .. failed .. ", watching " .. #SCREENS .. " screen types")
print("[GameTrailProbe] 0.2.2 started\n")
