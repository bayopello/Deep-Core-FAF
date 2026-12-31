-- The Chthon's own panel, on any map. Above the unit view, at the bottom left:
--   the card   what the creature under the mouse is, and all it does
--   the bar    the abilities of the creatures you have selected. Left click uses one
--              (some then ask for a target); right click, or its AUTO button, leaves it
--              on automatic or takes it off
-- The words and numbers come from lua/chdata.lua. The sim sends the state of each
-- creature through Sync.ChthonState, and gets the orders as the callback ChthonAbility.
local UIUtil = import('/lua/ui/uiutil.lua')
local LayoutHelpers = import('/lua/maui/layouthelpers.lua')
local Bitmap = import('/lua/maui/bitmap.lua').Bitmap
local Group = import('/lua/maui/group.lua').Group
local CircleShape = import('/lua/ui/game/shapes/circleshape.lua').CircleShape
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Blocks = import('/mods/the_chthon/lua/ui/blocks.lua')
local solid, label, frame, paragraph = Blocks.Solid, Blocks.Label, Blocks.Frame, Blocks.Paragraph

local ART = '/mods/the_chthon/textures/'
local WIDTH, TILE, ROW = 344, 170, 44
local HIVE, PASSIVE, READY = 'ffff9a4a', 'ff7ddc8c', 'ff9fe08a'
local TEXT, SOFT = Blocks.TEXT, Blocks.SOFT
local CHIP, CHIP_OVER = 'ff2a221b', 'ff55443a'
local HOVER = 0.35             -- seconds over a creature before its card comes up
local CURSOR = { ground = 'RULEUCC_AttackGround', enemy = 'RULEUCC_Attack', wreck = 'RULEUCC_Reclaim' }
local ASK = { ground = 'Click a place', enemy = 'Click an enemy', wreck = 'Click a wreck' }
local S = LayoutHelpers.ScaleNumber

local root, card, aim
local rows = {}                -- one per kind of creature selected
local state = {}               -- [entity id] = { auto = { [ability] = bool }, ready = { [ability] = game time } }

-- Where the unit view starts. With something selected, always as if it were up on
-- top of the orders: this way the bar doesn't jump when it comes and goes.
local function above()
    local view = import('/lua/ui/game/unitview.lua').controls
    if rows[1] then return view.parent.Bottom() - S(128) - view.bg.Height() end
    return view.bg.Top() - S(8)
end

-- the card --------------------------------------------------------------------

local function facts(a)
    local r = a.cooldown and a.cooldown > 1 and a.cooldown .. ' s to recover' or ''
    if a.range and a.range > 5 then r = r .. (r ~= '' and '  -  ' or '') .. 'range ' .. a.range end
    return r
end

local function closeCard()
    if card then card:Destroy() card = nil end
end

-- `only`: one of its abilities, for the bar. `foe`: whether it could be captured.
local function openCard(id, only, foe)
    local key = id .. (only or '') .. (foe and '!' or '')
    if card and card.key == key then return end
    closeCard()
    local c = Data.Brood[id]
    local g = Group(root)
    card = g
    g.key = key
    LayoutHelpers.SetWidth(g, WIDTH)
    LayoutHelpers.AtLeftIn(g, root, 8)
    g.Top:Set(0)
    g.Height:Set(10)
    LayoutHelpers.DepthOverParent(g, root, 60)
    frame(g, 'ee100d0b')
    g.line:SetSolidColor(HIVE)
    local head = label(g, c.name, 20, HIVE, UIUtil.titleFont)
    LayoutHelpers.AtLeftTopIn(head, g, 14, 8)
    LayoutHelpers.DepthOverParent(head, g, 5)
    local last = head
    local function entry(a, passive)
        local mark = passive and solid(g, PASSIVE) or Bitmap(g, ART .. 'abilities/' .. a.id .. '.dds')
        mark:DisableHitTest()
        LayoutHelpers.SetDimensions(mark, passive and 8 or 34, passive and 8 or 34)
        LayoutHelpers.DepthOverParent(mark, g, 5)
        local name = label(g, a.name, 16, passive and PASSIVE or HIVE)
        LayoutHelpers.AtLeftIn(name, g, 58)
        local under = last
        name.Top:Set(function() return under.Bottom() + S(10) end)
        LayoutHelpers.DepthOverParent(name, g, 5)
        LayoutHelpers.AtLeftIn(mark, g, passive and 28 or 14)
        mark.Top:Set(function() return name.Top() + S(passive and 6 or 2) end)
        local kind = label(g, passive and 'always' or facts(a), 13, SOFT)
        LayoutHelpers.AtRightIn(kind, g, 12)
        kind.Top:Set(function() return name.Top() + S(2) end)
        LayoutHelpers.DepthOverParent(kind, g, 5)
        last = paragraph(g, name, Data.Say(a, a.text), 14, WIDTH - 72, TEXT, 1)
        if a.auto then last = paragraph(g, last, 'Automatic:  ' .. Data.Say(a, a.auto), 13, WIDTH - 72, SOFT, 3) end
        if only then last = paragraph(g, last, 'Left click: ' .. (a.target and 'choose the target' or 'use it') .. '.  Right click: automatic or manual.', 13, WIDTH - 72, READY, 6) end
    end
    if not only then
        last = paragraph(g, head, c.role, 14, WIDTH - 28, SOFT, 1)
    end
    for _, a in ipairs(c.abilities or {}) do
        if not only or a.id == only then entry(a) end
    end
    if not only then
        for _, a in ipairs(c.passives or {}) do entry(a, true) end
        local note
        if c.infects then note = Data.INFECTION end
        if foe then note = (note and note .. ' ' or '') .. 'Engineers can capture it, and then it obeys you.' end
        if note then
            local gap = solid(g, '00000000')
            LayoutHelpers.SetDimensions(gap, 1, 6)
            LayoutHelpers.AtLeftIn(gap, g, 14)
            local under = last
            gap.Top:Set(function() return under.Bottom() end)
            last = paragraph(g, gap, note, 13, WIDTH - 28, SOFT, 1)
        end
    end
    local height = last.Bottom() + S(12)
    g.Height:Set(height)
    g.Top:Set(function() return math.max(S(4), (rows[1] and rows[1].Top() - S(6) or above()) - height) end)
    g:DisableHitTest(true)
end

-- choosing a target -------------------------------------------------------------

local function views()
    local w = import('/lua/ui/game/worldview.lua')
    local r = {}
    if w.viewLeft then table.insert(r, w.viewLeft) end
    if w.viewRight then table.insert(r, w.viewRight) end
    return r
end

local function order(args)
    SimCallback({ Func = 'ChthonAbility', Args = args }, true)
end

function Unaim()
    if not aim then return end
    for _, v in ipairs(aim.views) do
        if not IsDestroyed(v.view) then
            v.view.HandleEvent = v.old
            v.view.CursorOverride = nil
        end
    end
    for _, d in ipairs(aim.rings) do d:Destroy() end
    aim = nil
end

-- What a click means while a target is being chosen.
function Click(event)
    if event.Modifiers.Right then Unaim() return end
    local a, p = aim.ability, GetMouseWorldPos()
    local args = { id = a.id, x = p[1], z = p[3] }
    if a.target == 'enemy' then
        local info = GetRolloverInfo()
        if info and info.userUnit and IsEnemy(GetFocusArmy(), info.userUnit:GetArmy()) then args.target = info.userUnit:GetEntityId() end
    end
    order(args)
    import('/lua/ui/game/commandmode.lua').AddDefaultCommandFeedbackBlips(p)
    if not event.Modifiers.Shift then
        local this = aim
        ForkThread(function() WaitSeconds(0.1) if aim == this then Unaim() end end)      -- after the button is up
    end
end

-- A circle on the ground that follows `place()`.
local function ring(radius, place)
    for _, v in ipairs(aim.views) do
        local d = CircleShape(v.view, 0, -100, 0, radius, 'ffff9646', 0.12)
        d.Place = place
        table.insert(aim.rings, d)
    end
end

local function startAim(row)
    Unaim()
    local a = row.ability
    aim = { ability = a, row = row, views = {}, rings = {} }
    for _, view in ipairs(views()) do
        table.insert(aim.views, { view = view, old = rawget(view, 'HandleEvent') })
        view.CursorOverride = CURSOR[a.target]
        view.HandleEvent = function(self, event)
            if aim and (event.Type == 'ButtonPress' or event.Type == 'ButtonDClick') then Click(event) return true end
            if aim and event.Type == 'ButtonRelease' then return true end
            return self.__index.HandleEvent(self, event)
        end
    end
    if a.range and a.range > 5 then
        for k, u in ipairs(row.units) do
            if k <= 8 then ring(a.range, function() return not u:IsDead() and u:GetPosition() end) end
        end
    end
    if a.radius then ring(a.radius, GetMouseWorldPos) end
end

-- the bar -----------------------------------------------------------------------

local function status(row)
    local now, a = GetGameTimeSeconds(), row.ability
    local n, ready, auto, soonest = 0, 0, 0, nil
    for _, u in ipairs(row.units) do
        if not u:IsDead() then
            local s = state[u:GetEntityId()]
            local wait = math.max(0, (s and s.ready[a.id] or 0) - now)
            n = n + 1
            if wait <= 0 then ready = ready + 1 end
            if not s or s.auto[a.id] ~= false then auto = auto + 1 end
            if not soonest or wait < soonest then soonest = wait end
        end
    end
    return n, ready, auto, soonest or 0
end

local function use(row)
    local n, ready = status(row)
    if n == 0 then return end
    if aim and aim.row == row then Unaim() return end
    PlaySound(Sound { Bank = 'Interface', Cue = ready > 0 and 'UI_Tab_Click_01' or 'UI_Menu_Error_01' })
    if ready == 0 and row.ability.cooldown then return end
    if row.ability.target then startAim(row) else order({ id = row.ability.id }) end
end

local function toggle(row)
    local n, _, auto = status(row)
    order({ id = row.ability.id, auto = auto < n })
    PlaySound(Sound { Bank = 'Interface', Cue = 'UI_Mini_Rollover' })
end

-- One tile per kind of creature, in two columns from the bottom up.
local function makeRow(id, ability, units, k, total)
    local r = Bitmap(root)
    rows[k] = r
    r.id, r.ability, r.units = id, ability, units
    r:SetSolidColor(Blocks.BACK)
    LayoutHelpers.SetDimensions(r, TILE, ROW)
    local line, column = math.floor((k - 1) / 2), math.mod(k - 1, 2)
    local lines = math.floor((total + 1) / 2)
    LayoutHelpers.AtLeftIn(r, root, 8 + column * (TILE + 4))
    r.Top:Set(function() return above() - S((lines - line) * (ROW + 4) - 4) end)
    LayoutHelpers.DepthOverParent(r, root, 50)
    local icon = Bitmap(r, ART .. 'abilities/' .. ability.id .. '.dds')
    icon:DisableHitTest()
    LayoutHelpers.SetDimensions(icon, ROW - 4, ROW - 4)
    LayoutHelpers.AtLeftTopIn(icon, r, 2, 2)
    LayoutHelpers.DepthOverParent(icon, r, 1)
    r.shade = solid(r, 'c0000000')                 -- drains as it recovers
    LayoutHelpers.AtLeftTopIn(r.shade, icon)
    r.shade.Width:Set(icon.Width)
    r.shade.Height:Set(0)
    LayoutHelpers.DepthOverParent(r.shade, icon, 1)
    r.icon = icon
    local name = label(r, ability.name, 14, HIVE)
    LayoutHelpers.AtLeftTopIn(name, r, ROW + 4, 4)
    LayoutHelpers.DepthOverParent(name, r, 2)
    r.text = label(r, '', 12, SOFT)
    LayoutHelpers.AtLeftTopIn(r.text, r, ROW + 4, 25)
    LayoutHelpers.DepthOverParent(r.text, r, 2)
    local chip = Bitmap(r)
    chip:SetSolidColor(CHIP)
    LayoutHelpers.SetDimensions(chip, 50, 18)
    LayoutHelpers.AtRightTopIn(chip, r, 3, 3)
    LayoutHelpers.DepthOverParent(chip, r, 3)
    r.chip = label(chip, 'AUTO', 11, READY)
    LayoutHelpers.AtCenterIn(r.chip, chip)
    LayoutHelpers.DepthOverParent(r.chip, chip, 1)
    chip.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' or ev.Type == 'ButtonDClick' then toggle(r) return true
        elseif ev.Type == 'MouseEnter' then self:SetSolidColor(CHIP_OVER) r.over = true return true
        elseif ev.Type == 'MouseExit' then self:SetSolidColor(CHIP) r.over = false return true end
    end
    r.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' or ev.Type == 'ButtonDClick' then
            if ev.Modifiers.Right then toggle(self) else use(self) end
            return true
        elseif ev.Type == 'MouseEnter' then self.over = true return true
        elseif ev.Type == 'MouseExit' then self.over = false return true end
    end
    return r
end

local function refresh(row)
    local n, ready, auto, soonest = status(row)
    local a = row.ability
    local aiming = aim and aim.row == row
    row:SetSolidColor(aiming and 'f05a3416' or row.over and 'e0302620' or Blocks.BACK)
    local who = Data.Brood[row.id].name .. (n > 1 and ' x' .. n or '')
    if aiming then row.text:SetText(ASK[a.target])
    elseif not a.cooldown or a.cooldown <= 1 then row.text:SetText(who)
    elseif ready == n then row.text:SetText(who .. ', ready')
    elseif ready > 0 then row.text:SetText(who .. ', ' .. ready .. ' ready')
    else row.text:SetText(who .. ', ' .. math.ceil(soonest) .. ' s') end
    row.text:SetColor(aiming and 'ffffd24a' or ready > 0 and SOFT or 'ffff8a6a')
    local left = ready == 0 and a.cooldown and math.min(1, soonest / a.cooldown) or 0
    row.shade.Height:Set(function() return math.floor(row.icon.Height() * left) end)
    row.chip:SetText(auto == n and 'AUTO' or auto == 0 and 'MANUAL' or 'MIXED')
    row.chip:SetColor(auto == n and READY or auto == 0 and SOFT or 'ffffd24a')
end

-- What the queen remembers: a film. Its button is over her abilities.
local QUEENS, reel = { chl0001 = true, chl0002 = true, chl0003 = true, chl0004 = true }, nil

local function memory(units)
    if reel then reel:Destroy() reel = nil end
    local queen
    for _, u in units or {} do if QUEENS[u:GetBlueprint().BlueprintId] then queen = true end end
    if not queen or not rows[1] then return end
    reel = Bitmap(root)
    reel:SetSolidColor(CHIP)
    LayoutHelpers.SetDimensions(reel, 78, 20)
    LayoutHelpers.AtLeftIn(reel, root, 8)
    reel.Top:Set(function() return rows[1].Top() - S(24) end)
    LayoutHelpers.DepthOverParent(reel, root, 50)
    local t = label(reel, 'MEMORY', 12, HIVE)
    LayoutHelpers.AtCenterIn(t, reel)
    LayoutHelpers.DepthOverParent(t, reel, 1)
    reel.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' then import('/mods/the_chthon/lua/ui/film.lua').Play('TheLongWar') return true
        elseif ev.Type == 'MouseEnter' then self:SetSolidColor(CHIP_OVER) return true
        elseif ev.Type == 'MouseExit' then self:SetSolidColor(CHIP) return true end
    end
end

local function selected(units)
    Unaim()
    for _, r in ipairs(rows) do r:Destroy() end
    rows = {}
    closeCard()
    local kinds, list = {}, {}
    for _, u in units or {} do
        local id = u:GetBlueprint().BlueprintId
        for n, a in ipairs((Data.Brood[id] or {}).abilities or {}) do
            local s = state[u:GetEntityId()]
            if not (a.needs and (not s or s.lacks and s.lacks[a.id])) then
                local kind = id .. a.id
                if not kinds[kind] then
                    kinds[kind] = {}
                    table.insert(list, { id = id, a = a, n = n })
                end
                table.insert(kinds[kind], u)
            end
        end
    end
    table.sort(list, function(a, b) return a.id < b.id or a.id == b.id and a.n < b.n end)
    local total = math.min(10, table.getn(list))
    for k = 1, total do
        makeRow(list[k].id, list[k].a, kinds[list[k].id .. list[k].a.id], k, total)
        refresh(rows[k])
    end
    memory(units)
end

-- For the keys (hook/lua/keymap/keyactions.lua): the first, second... of the bar.
function Key(k, switch)
    local row = rows[k]
    if row then if switch then toggle(row) else use(row) end end
end

-- the turrets that grow: the game draws the range they were born with, this is the one
-- they have now. Only of the ones you have selected.
local ranges, chosen = {}, {}

local function growth(u)
    local g = Data.Passive(string.lower(u:GetUnitId()), 'Growth')
    return g and g.stages[math.min(table.getn(g.stages), (u:GetStat('VetLevel', 0).Value or 0) + 1)]
end

local function ring()
    for id, r in ranges do
        if not chosen[id] or IsDestroyed(chosen[id]) or chosen[id]:IsDead() then
            for _, d in ipairs(r.rings) do d:Destroy() end
            ranges[id] = nil
        end
    end
    local n = 0
    for id, u in chosen do
        local now = not IsDestroyed(u) and not u:IsDead() and growth(u)
        if now and n < 20 then
            n = n + 1
            local r = ranges[id]
            if not r or r.range ~= now.range then
                if r then for _, d in ipairs(r.rings) do d:Destroy() end end
                r = { range = now.range, rings = {} }
                ranges[id] = r
                local p = u:GetPosition()
                for _, v in ipairs(views()) do table.insert(r.rings, CircleShape(v, p[1], p[2], p[3], now.range, 'ffff9a4a', 0.12)) end
            end
        end
    end
end

-- The queen came out of her cocoon as another unit: whoever had her selected, or in a
-- group, still has her. The new one takes a moment to get to the interface.
local queens = {}              -- the ones of the last selection, by id

local function keep(units)
    if units and units[1] then
        queens = {}
        for _, u in units do
            if u:IsInCategory('COMMAND') then queens[u:GetEntityId()] = u end
        end
        return
    end
    for id, u in queens do         -- nothing selected: because they are gone, or because the player said so
        if not IsDestroyed(u) and not u:IsDead() then queens[id] = nil end
    end
end

local function follow(c, others)
    for _ = 1, 40 do
        local new = GetUnitById(c.new)
        if new and not new:IsDead() then
            for _, set in import('/lua/ui/game/selection.lua').selectionSets do
                local had
                for u in set do
                    local ok, id = pcall(u.GetEntityId, u)
                    if ok and id == c.old then had = u end
                end
                if had then
                    set[had] = nil
                    set[new] = true
                end
            end
            if others then
                local all = { new }
                for _, u in others do if not IsDestroyed(u) and not u:IsDead() then table.insert(all, u) end end
                SelectUnits(all)
            end
            return
        end
        WaitFrames(2)
    end
end

local function changed(list)
    for _, c in list do
        if c.army == GetFocusArmy() then
            local others
            if queens[c.old] then
                others = {}
                for id, u in chosen do if id ~= c.old then table.insert(others, u) end end
            end
            ForkThread(follow, c, others)
        end
    end
end

function Create(parent)
    root = Group(parent)
    LayoutHelpers.FillParent(root, parent)
    root.Depth:Set(function() return parent.Depth() + 60 end)
    root:DisableHitTest()
    AddOnSyncHashedCallback(function(data)
        local new
        for id, s in data do
            local was = state[id]
            if chosen[id] and was and table.getsize(was.lacks or {}) ~= table.getsize(s.lacks or {}) then new = true end
            state[id] = s
        end
        if new then selected(GetSelectedUnits()) end        -- an improvement brought something new
    end, 'ChthonState', 'ChthonPanel')
    import('/lua/ui/game/gamemain.lua').ObserveSelection:AddObserver(function(s)
        chosen = {}
        for _, u in s.newSelection or {} do chosen[u:GetEntityId()] = u end
        keep(s.newSelection)
        selected(s.newSelection)
        ring()
    end, 'ChthonPanel')
    AddOnSyncHashedCallback(changed, 'ChthonChanged', 'ChthonPanel')

    local hovered, over, beat = nil, 0, 0
    root:SetNeedsFrameUpdate(true)
    root.OnFrame = function(self, delta)
        if aim then
            for _, d in ipairs(aim.rings) do
                local p = d.Place()
                if p then d:SetPosition(p[1], p[2], p[3]) end
            end
        end
        local info = GetRolloverInfo()
        local id = info and info.blueprintId and string.lower(info.blueprintId)
        if id and Data.Brood[id] and not aim then
            if hovered ~= id then hovered, over = id, 0 end
            over = over + delta
            if over > HOVER then
                local u = info.userUnit
                openCard(id, nil, id ~= 'chl0401' and u and not u:GetCustomName(u) and GetFocusArmy() > 0 and IsEnemy(GetFocusArmy(), u:GetArmy()))
            end
        else
            hovered = nil
            local row
            for _, r in ipairs(rows) do if r.over then row = r end end
            if row and not aim then openCard(row.id, row.ability.id) else closeCard() end
        end
        beat = beat + delta
        if beat > 0.1 then
            beat = 0
            for _, r in ipairs(rows) do refresh(r) end
            ring()
        end
    end
end
