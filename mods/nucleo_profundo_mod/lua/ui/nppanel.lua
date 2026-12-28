-- Deep Core's interface. The map script sends, through Sync:
--   NPEstado   noise, nests, tech, rooms, objective, timer (every second)
--   NPAvisos   news; clicking one with a position moves the camera there
--   NPRadio    campaign-style transmissions, at the top of the screen
--   NPMarcas   places to mark in the world (elevator, core, rooms, nests)
--   NPCine     camera shots; a click or Escape skips them
--   NPFin      the end: victory or defeat
local UIUtil = import('/lua/ui/uiutil.lua')
local LayoutHelpers = import('/lua/maui/layouthelpers.lua')
local Bitmap = import('/lua/maui/bitmap.lua').Bitmap
local Group = import('/lua/maui/group.lua').Group
local WrapText = import('/lua/maui/text.lua').WrapText

local WIDTH = 300
local BACK, EDGE = 'd0100d0b', 'ff6b5236'
local TEXT, SOFT = 'fff1e8da', 'ffa8998a'
local COLOR = { bien = 'ff7ddc8c', alerta = 'ffff6a3c', eco = 'ff6fd0ff' }
local MARK = { ascensor = 'ffffd24a', nucleo = 'ff5fe6ff', sala = 'ff7ddc8c', oculta = 'ffa8998a', enemigo = 'ffff5030' }
local MAX_NEWS = 4

local panel, root, news = nil, nil, {}
local S = LayoutHelpers.ScaleNumber

-- building blocks ------------------------------------------------------------

local function solid(parent, c)
    local b = Bitmap(parent)
    b:SetSolidColor(c)
    b:DisableHitTest()
    return b
end

local function label(parent, t, size, c, font)
    local x = UIUtil.CreateText(parent, t, size, font or UIUtil.bodyFont)
    x:SetColor(c or TEXT)
    x:SetDropShadow(true)
    x:DisableHitTest()
    return x
end

local function frame(g, back)
    local f = solid(g, back or BACK)
    LayoutHelpers.FillParent(f, g)
    f.Depth:Set(function() return g.Depth() end)
    local l = solid(g, EDGE)
    LayoutHelpers.AtLeftTopIn(l, g)
    l.Bottom:Set(g.Bottom)
    LayoutHelpers.SetWidth(l, 3)
    g.line = l
end

-- A bar: `Put(0..1, colour)`
local function bar(parent, width, height)
    local g = Group(parent)
    LayoutHelpers.SetDimensions(g, width, height)
    local f = solid(g, 'ff2a221b')
    LayoutHelpers.FillParent(f, g)
    local r = solid(g, 'ff7ddc8c')
    LayoutHelpers.AtLeftTopIn(r, g)
    r.Bottom:Set(g.Bottom)
    LayoutHelpers.DepthOverParent(r, f, 1)
    r.Width:Set(1)
    g.Put = function(self, v, c)
        local part = math.max(0, math.min(1, v))
        r.Width:Set(function() return math.max(1, math.floor(g.Width() * part)) end)
        r:SetSolidColor(c)
    end
    return g
end

-- Wrapped text under `above`; returns the last line.
local function paragraph(parent, above, t, size, width, c, gap)
    local probe = label(parent, '', size)
    local last = above
    for k, line in ipairs(WrapText(t, S(width), function(s) return probe:GetStringAdvance(s) end)) do
        local l = label(parent, line, size, c)
        LayoutHelpers.Below(l, last, k == 1 and (gap or 1) or 1)
        LayoutHelpers.DepthOverParent(l, parent, 5)
        last = l
    end
    probe:Destroy()
    return last
end

local function button(parent, t, width, onClick)
    local b = Bitmap(parent)
    b:SetSolidColor('ff3a4d5c')
    LayoutHelpers.SetDimensions(b, width, 32)
    local l = label(b, t, 16)
    LayoutHelpers.AtCenterIn(l, b)
    LayoutHelpers.DepthOverParent(l, b, 1)
    b.HandleEvent = function(self, ev)
        if ev.Type == 'MouseEnter' then self:SetSolidColor('ff55748a') return true
        elseif ev.Type == 'MouseExit' then self:SetSolidColor('ff3a4d5c') return true
        elseif ev.Type == 'ButtonPress' then onClick() return true end
    end
    return b
end

local function clock(s) return string.format('%d:%02d', math.floor(s / 60), math.mod(s, 60)) end

-- how to play ----------------------------------------------------------------

local help = nil
local HELP = {
    { 'Your mission', 'Find the Core hidden in this mountain, beat its guardian and bring the Core back to the ELEVATOR in the middle of the map. You lose if every commander dies.', 'nucleo' },
    { '1.  Dig', 'Order an excavator, an engineer or your commander to RECLAIM the boulders in the walls. Excavators tunnel straight on by themselves. Build more in any land factory.', 'ascensor' },
    { '2.  Explore and claim rooms', 'Rooms are hidden in the rock and move every game; an Echo tells you when one is close. Walk a unit up to the green terminal to claim the reward: mass, relics, allies or tech.', 'sala' },
    { '3.  Mind the noise', 'Digging fills the noise bar. When it is full, a nest tunnels to your base. Creatures also break through the walls every minute or two, so build defences early. Destroy nests to weaken them.', 'enemigo' },
    { '4.  Open the vault', 'T2 Archive: T2 units, and the map expands.  T3 Archive: T3 units, and the vault opens. Beat the guardian, hold a unit by the Core, then escort the Core Carrier to the elevator.', 'nucleo' },
}

function ShowHelp()
    if help then help:Destroy() help = nil return end
    help = Group(GetFrame(0))
    LayoutHelpers.SetWidth(help, 620)
    LayoutHelpers.AtHorizontalCenterIn(help, GetFrame(0))
    help.Top:Set(function() return math.floor(GetFrame(0).Height() * 0.14) end)
    help.Depth:Set(GetFrame(0):GetTopmostDepth() + 10)
    frame(help, 'f0100d0b')
    help.line:SetSolidColor(MARK.nucleo)
    local title = label(help, 'DEEP CORE', 30, MARK.nucleo, UIUtil.titleFont)
    LayoutHelpers.AtLeftTopIn(title, help, 24, 16)
    LayoutHelpers.DepthOverParent(title, help, 5)
    local last = title
    for _, h in ipairs(HELP) do
        local t = label(help, h[1], 18, MARK[h[3]])
        LayoutHelpers.Below(t, last, 12)
        LayoutHelpers.DepthOverParent(t, help, 5)
        last = paragraph(help, t, h[2], 15, 570, TEXT, 2)
    end
    local ok = button(help, 'Start digging', 180, function() ShowHelp() end)
    ok.Top:Set(function() return last.Bottom() + S(18) end)
    LayoutHelpers.AtHorizontalCenterIn(ok, help)
    LayoutHelpers.DepthOverParent(ok, help, 5)
    help.Bottom:Set(function() return ok.Bottom() + S(18) end)
    help.Height:Set(function() return help.Bottom() - help.Top() end)
end

-- status panel ---------------------------------------------------------------

local function status(e)
    if not panel then return end
    local r = e.ruido / 100
    local c = r < 0.45 and 'ff7ddc8c' or (r < 0.7 and 'fff0c040' or 'ffff5030')
    if e.final then
        panel.noiseName:SetText('The mountain is awake')
        panel.noise:Put(1, 'ffff5030')
        panel.noiseValue:SetText('')
    elseif e.nidos == 0 then
        panel.noiseName:SetText('Noise: no nests left here')
        panel.noise:Put(r, 'ff7ddc8c')
        panel.noiseValue:SetText('')
    else
        panel.noiseName:SetText('Noise')
        panel.noise:Put(r, c)
        panel.noiseValue:SetText(e.ruido .. ' %')
        panel.noiseValue:SetColor(c)
    end
    local goal = e.progreso and ('Extracting the Core: ' .. math.floor(e.progreso * 100) .. ' %') or e.objetivo
    if goal ~= panel.goalText then
        panel.goalText = goal
        local lines = WrapText(goal, S(WIDTH - 26), function(s) return panel.goal1:GetStringAdvance(s) end)
        panel.goal1:SetText(lines[1] or '')
        panel.goal2:SetText(lines[2] or '')
    end
    panel.goal1:SetColor(e.progreso and COLOR.eco or TEXT)
    panel.facts:SetText('Tech T' .. e.tecnica .. '   ·   Rooms claimed ' .. e.salas .. '/' .. e.total .. '   ·   Nests ' .. e.nidos)
    if e.tiempo then
        LayoutHelpers.SetHeight(panel, 134)
        panel.timer:SetText('Collapse in ' .. clock(e.tiempo))
        panel.timer:SetColor(e.tiempo < 180 and 'ffff5030' or 'fff0c040')
    end
end

local function drop(a)
    for k, v in ipairs(news) do
        if v == a then table.remove(news, k) break end
    end
    a:Destroy()
end

local function arrange()
    local above = panel
    for _, a in ipairs(news) do
        LayoutHelpers.Below(a, above, 6)
        above = a
    end
end

local function goTo(x, z, zoom, seconds)
    GetCamera('WorldCamera'):MoveTo({ x, 20, z }, { 3.14159, 1.1, 0 }, zoom, seconds)
end

local function addNews(d)
    if table.getn(news) >= MAX_NEWS then drop(news[1]) end
    local a = Group(panel)
    LayoutHelpers.SetWidth(a, WIDTH)
    LayoutHelpers.AtLeftIn(a, panel)
    frame(a)
    local c = COLOR[d.tipo] or TEXT
    a.line:SetSolidColor(c)
    local t = label(a, d.titulo, 15, c)
    LayoutHelpers.AtLeftTopIn(t, a, 12, 5)
    LayoutHelpers.DepthOverParent(t, a, 5)
    local last = paragraph(a, t, d.texto, 13, WIDTH - 26)
    a.Bottom:Set(function() return last.Bottom() + S(6) end)
    a.Height:Set(function() return a.Bottom() - a.Top() end)
    a.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' then
            if d.pos and not ev.Modifiers.Right then goTo(d.pos[1], d.pos[3], 90, 0.6) end
            drop(a)
            arrange()
            return true
        end
    end
    table.insert(news, a)
    arrange()
    if d.pos and d.tipo == 'alerta' then PlaySound(Sound({ Bank = 'Interface', Cue = 'Aeon_Select_Radar' })) end
    ForkThread(function()
        WaitSeconds(d.tipo == 'alerta' and 14 or 11)
        for _, v in ipairs(news) do
            if v == a then drop(a) arrange() break end
        end
    end)
end

-- radio ----------------------------------------------------------------------

local queue, talking = {}, false
local cine = nil

local function radio(list)
    for _, d in ipairs(list) do table.insert(queue, d) end
    if talking then return end
    talking = true
    ForkThread(function()
        while table.getn(queue) > 0 do
            while cine do WaitSeconds(0.3) end
            local d = table.remove(queue, 1)
            local g = Group(root)
            LayoutHelpers.SetWidth(g, 560)
            LayoutHelpers.AtHorizontalCenterIn(g, root)
            g.Top:Set(function() return root.Top() + S(96) end)
            LayoutHelpers.DepthOverParent(g, root, 30)
            frame(g)
            g:DisableHitTest(true)
            g.line:SetSolidColor(COLOR.eco)
            local who = label(g, d.quien, 13, COLOR.eco)
            LayoutHelpers.AtLeftTopIn(who, g, 14, 7)
            LayoutHelpers.DepthOverParent(who, g, 5)
            local last = paragraph(g, who, d.texto, 16, 530, TEXT, 3)
            g.Bottom:Set(function() return last.Bottom() + S(9) end)
            g.Height:Set(function() return g.Bottom() - g.Top() end)
            PlaySound(Sound({ Bank = 'Interface', Cue = 'UI_Tab_Click_01' }))
            WaitSeconds(4 + string.len(d.texto) * 0.05)
            g:Destroy()
        end
        talking = false
    end)
end

-- world markers --------------------------------------------------------------

local marks = {}

local function newMark()
    local g = Group(root)
    LayoutHelpers.SetDimensions(g, 10, 10)
    LayoutHelpers.DepthOverParent(g, root, 2)
    g:DisableHitTest(true)
    g.halo = solid(g, 'ffffffff')
    g.dot = solid(g, 'ffffffff')
    g.text = label(g, '', 14)
    g.sub = label(g, '', 12, SOFT)
    LayoutHelpers.AtCenterIn(g.halo, g)
    LayoutHelpers.AtCenterIn(g.dot, g)
    LayoutHelpers.DepthOverParent(g.halo, g, 1)
    LayoutHelpers.DepthOverParent(g.dot, g, 2)
    LayoutHelpers.DepthOverParent(g.text, g, 3)
    LayoutHelpers.DepthOverParent(g.sub, g, 3)
    LayoutHelpers.CenteredBelow(g.text, g.dot, 4)
    LayoutHelpers.CenteredBelow(g.sub, g.text, 0)
    g.Left:Set(0)
    g.Top:Set(0)
    return g
end

local shown = {}

local function putMarks(list)
    shown = list
    for k, m in ipairs(list) do
        local g = marks[k]
        if not g then
            g = newMark()
            marks[k] = g
        end
        local c = MARK[m.tipo] or TEXT
        g.dot:SetSolidColor(c)
        g.text:SetText(m.texto)
        g.text:SetColor(c)
        g.text:SetFont(UIUtil.bodyFont, m.grande and 26 or 14)
        g.sub:SetFont(UIUtil.bodyFont, m.grande and 17 or 12)
        g.halo:SetSolidColor('70' .. string.sub(c, 3))
        LayoutHelpers.SetDimensions(g.dot, m.grande and 20 or 8, m.grande and 20 or 8)
        g:Show()
    end
    for k = table.getn(list) + 1, table.getn(marks) do marks[k]:Hide() end
end

local time = 0

-- Every frame: each marker over its place, or at the screen's edge pointing to it.
local function moveMarks(dt)
    time = time + dt
    local view = import('/lua/ui/game/worldview.lua').viewLeft
    if not view then return end
    local w, h = view.Width(), view.Height()
    local pulse = 1 + 0.35 * math.sin(time * 4)
    for k, m in ipairs(shown) do
        local g = marks[k]
        local x, z = m.x, m.z
        if m.unidad then
            local u = GetUnitById(m.unidad)
            if u and not u:IsDead() then local p = u:GetPosition() x, z = p[1], p[3] end
        end
        local p = view:Project(Vector(x, 24, z))
        local px, py = p[1] or p.x, p[2] or p.y
        local rawPx, rawPy = px, py
        local edge = S(m.grande and 95 or 30)
        local inside = px > edge and py > edge and px < w - edge and py < h - edge
        if not inside and not m.grande then
            g:Hide()
        else
            if g:IsHidden() then g:Show() end
            px = math.max(edge, math.min(w - edge, px))
            py = math.max(S(120), math.min(h - S(190), py))
            -- At the left edge, keep below the place of the minimap.
            if not inside and px < S(340) and py < S(410) then py = S(410) end
            -- At the right edge, keep left of the panel and its news.
            if not inside and py < S(620) then px = math.min(px, w - S(84 + WIDTH + 90)) end
            g.Left:Set(math.floor(view.Left() + px - g.Width() / 2))
            g.Top:Set(math.floor(view.Top() + py - g.Height() / 2))
            local size = (m.grande and (m.activo and 64 or 38) or 12) * (m.grande and pulse or 1)
            LayoutHelpers.SetDimensions(g.halo, size, size)
            if m.progreso then
                g.sub:SetText(math.floor(m.progreso * 100) .. ' %')
            elseif m.grande and not inside then
                local c = GetCamera('WorldCamera'):GetFocusPosition()
                local d = math.floor(VDist2(c[1], c[3], x, z)) .. ' m'
                g.sub:SetText(rawPx < edge and '<<  ' .. d or rawPx > w - edge and d .. '  >>' or rawPy < edge and '^  ' .. d or 'v  ' .. d)
                g.sub:SetColor(TEXT)
            else
                g.sub:SetText('')
            end
        end
    end
end

-- cutscenes ------------------------------------------------------------------

local function endCine(helpAfter)
    if not cine then return end
    local c = cine
    cine = nil
    GetCamera('WorldCamera'):RestoreSettings(c.saved)
    c:Destroy()
    if helpAfter then ShowHelp() end
end

local firstCine = true

function Play(shots)
    if cine then endCine() end
    local first = firstCine
    firstCine = false
    local g = Bitmap(GetFrame(0))
    g:SetSolidColor('00000000')
    LayoutHelpers.FillParent(g, GetFrame(0))
    -- A bitmap takes its size from its texture, and this one has none.
    g.Width:Set(function() return g.Right() - g.Left() end)
    g.Height:Set(function() return g.Bottom() - g.Top() end)
    g.Depth:Set(GetFrame(0):GetTopmostDepth() + 5)
    for k = 1, 2 do
        local b = solid(g, 'ff000000')
        b.Left:Set(g.Left)
        b.Right:Set(g.Right)
        b.Width:Set(function() return b.Right() - b.Left() end)
        b.Height:Set(function() return math.floor(GetFrame(0).Height() * 0.14) end)
        if k == 1 then b.Top:Set(g.Top) else b.Bottom:Set(g.Bottom) end
        LayoutHelpers.DepthOverParent(b, g, 1)
        g.bar = b
    end
    local t = label(g, '', 24)
    LayoutHelpers.AtHorizontalCenterIn(t, g.bar)
    LayoutHelpers.AtTopIn(t, g.bar, 14)
    LayoutHelpers.DepthOverParent(t, g, 3)
    local skip = label(g, 'Click to skip', 13, SOFT)
    LayoutHelpers.AtRightTopIn(skip, g.bar, 20, 8)
    LayoutHelpers.DepthOverParent(skip, g, 3)
    g.saved = GetCamera('WorldCamera'):SaveSettings()
    cine = g
    g.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' then endCine(first) end
        return true
    end
    ForkThread(function()
        for _, s in ipairs(shots) do
            if cine ~= g then return end
            t:SetText(s.texto)
            goTo(s.x, s.z, s.zoom, 1.2)
            WaitSeconds(s.segundos)
        end
        if cine == g then endCine(first) end
    end)
end

-- the end --------------------------------------------------------------------

function TheEnd(e)
    local g = Group(GetFrame(0))
    LayoutHelpers.SetDimensions(g, 620, 170)
    LayoutHelpers.AtHorizontalCenterIn(g, GetFrame(0))
    g.Top:Set(function() return math.floor(GetFrame(0).Height() * 0.3) end)
    g.Depth:Set(GetFrame(0):GetTopmostDepth() + 20)
    frame(g, 'f0100d0b')
    local c = e.victoria and COLOR.bien or 'ffff5030'
    g.line:SetSolidColor(c)
    local t = label(g, e.victoria and 'VICTORY' or 'DEFEAT', 44, c, UIUtil.titleFont)
    LayoutHelpers.AtHorizontalCenterIn(t, g)
    LayoutHelpers.AtTopIn(t, g, 18)
    LayoutHelpers.DepthOverParent(t, g, 5)
    local s = label(g, e.texto, 18)
    LayoutHelpers.CenteredBelow(s, t, 6)
    LayoutHelpers.DepthOverParent(s, g, 5)
    local n = label(g, 'The game ends, and its clock stops, in a few seconds.', 13, SOFT)
    LayoutHelpers.CenteredBelow(n, s, 12)
    LayoutHelpers.DepthOverParent(n, g, 5)
    g.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' then g:Destroy() return true end
    end
end

-- start ----------------------------------------------------------------------

function Crea(parent)
    if root then root:Destroy() end
    news, marks, shown = {}, {}, {}
    root = Group(parent)
    LayoutHelpers.FillParent(root, parent)
    root:DisableHitTest()
    root:SetNeedsFrameUpdate(true)
    root.OnFrame = function(self, dt) moveMarks(dt) end

    panel = Group(root)
    LayoutHelpers.SetDimensions(panel, WIDTH, 112)
    LayoutHelpers.AtRightTopIn(panel, parent, 84, 170)
    LayoutHelpers.DepthOverParent(panel, root, 20)
    frame(panel)
    panel:DisableHitTest()

    panel.noiseName = label(panel, 'Noise', 14, SOFT)
    LayoutHelpers.AtLeftTopIn(panel.noiseName, panel, 12, 7)
    panel.noiseValue = label(panel, '0 %', 14)
    LayoutHelpers.AtRightTopIn(panel.noiseValue, panel, 40, 7)
    panel.noise = bar(panel, WIDTH - 24, 9)
    LayoutHelpers.AtLeftTopIn(panel.noise, panel, 12, 28)
    panel.goal1 = label(panel, '', 14)
    LayoutHelpers.AtLeftTopIn(panel.goal1, panel, 12, 46)
    panel.goal2 = label(panel, '', 14)
    LayoutHelpers.AtLeftTopIn(panel.goal2, panel, 12, 64)
    panel.facts = label(panel, '', 12, SOFT)
    LayoutHelpers.AtLeftTopIn(panel.facts, panel, 12, 88)
    panel.timer = label(panel, '', 16, 'fff0c040')
    LayoutHelpers.AtLeftTopIn(panel.timer, panel, 12, 107)
    panel.help = Bitmap(panel)
    panel.help:SetSolidColor('ff3a4d5c')
    LayoutHelpers.SetDimensions(panel.help, 20, 18)
    LayoutHelpers.AtRightTopIn(panel.help, panel, 12, 6)
    local q = label(panel.help, '?', 14)
    LayoutHelpers.AtCenterIn(q, panel.help)
    LayoutHelpers.DepthOverParent(q, panel.help, 1)
    panel.help.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' then ShowHelp() return true end
    end
    for _, c in ipairs({ panel.noiseName, panel.noiseValue, panel.noise, panel.goal1, panel.goal2, panel.facts, panel.timer, panel.help }) do
        LayoutHelpers.DepthOverParent(c, panel, 5)
    end

    local id = 'DeepCore'
    AddOnSyncHashedCallback(status, 'NPEstado', id)
    AddOnSyncHashedCallback(function(list) for _, d in ipairs(list) do addNews(d) end end, 'NPAvisos', id)
    AddOnSyncHashedCallback(radio, 'NPRadio', id)
    AddOnSyncHashedCallback(putMarks, 'NPMarcas', id)
    AddOnSyncHashedCallback(Play, 'NPCine', id)
    AddOnSyncHashedCallback(TheEnd, 'NPFin', id)

    -- without cutscenes, the briefing comes up by itself
    if tostring((SessionGetScenarioInfo().Options or {}).NPCutscenes or 1) == '0' then
        ForkThread(function() WaitSeconds(3) firstCine = false ShowHelp() end)
    end
end
