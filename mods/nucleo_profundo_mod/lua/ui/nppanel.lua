-- Deep Core's interface. The map script sends, through Sync:
--   NPEstado   noise, nests, tech, rooms, objective, timer (every second)
--   NPAvisos   news; clicking one with a position moves the camera there
--   NPRadio    campaign-style transmissions, at the top of the screen
--   NPMarcas   places to mark in the world (elevator, core, rooms, nests)
--   NPCine     camera shots; a click or Escape skips them
--   NPFin      the end: victory or defeat
--   NPVoto     the vote going on, once a second
-- And sends to it, as a SimCallback: votes, and a number to shuffle the map.
local UIUtil = import('/lua/ui/uiutil.lua')
local LayoutHelpers = import('/lua/maui/layouthelpers.lua')
local Bitmap = import('/lua/maui/bitmap.lua').Bitmap
local Group = import('/lua/maui/group.lua').Group
local WrapText = import('/lua/maui/text.lua').WrapText

local WIDTH = 300
local BACK, EDGE = 'd0100d0b', 'ff6b5236'
local TEXT, SOFT = 'fff1e8da', 'ffa8998a'
local COLOR = { bien = 'ff7ddc8c', alerta = 'ffff6a3c', eco = 'ff6fd0ff' }
local MARK = { ascensor = 'ffffd24a', nucleo = 'ff5fe6ff', sala = 'ff7ddc8c', oculta = 'ffa8998a', punto = 'ff62b8ff', enemigo = 'ffff5030' }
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
    { '2.  Explore and claim rooms', 'Rooms are hidden in the rock and change every game; an Echo tells you when one is close. Walk a unit up to the green terminal to claim the reward: mass, relics, allies or tech.', 'sala' },
    { '3.  Hold what you take', 'Archives unlock tech. If one is destroyed you lose 5 minutes and the guardian grows stronger. Relics work for whoever stands next to them, so leave somebody there.', 'punto' },
    { '4.  Mind the noise and the nests', 'Digging fills the noise bar, and when it is full a nest attacks. Nests breed all the time, fight back, and burst into living bombs when they die. Each one you kill weakens every attack.', 'enemigo' },
    { '5.  Take the Core before time runs out', 'The T2 Archive expands the map, the T3 Archive opens the vault. Beat the Warden, hold a unit by the Core and escort it home. When the countdown ends, the Reaping begins.', 'nucleo' },
}

function ShowHelp()
    if help then help:Destroy() help = nil return end
    help = Group(GetFrame(0))
    LayoutHelpers.SetWidth(help, 620)
    LayoutHelpers.AtHorizontalCenterIn(help, GetFrame(0))
    help.Top:Set(function() return math.floor(GetFrame(0).Height() * 0.1) end)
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

-- the guardian's health, at the top of the screen -------------------------------

local bossBar = nil

local function boss(b)
    if not b then
        if bossBar then bossBar:Destroy() bossBar = nil end
        return
    end
    if not bossBar then
        local g = Group(root)
        LayoutHelpers.SetDimensions(g, 520, 44)
        LayoutHelpers.AtHorizontalCenterIn(g, root)
        g.Top:Set(function() return root.Top() + S(64) end)
        LayoutHelpers.DepthOverParent(g, root, 25)
        g:DisableHitTest(true)
        g.name = label(g, '', 20, 'ffff7a50', UIUtil.titleFont)
        LayoutHelpers.AtHorizontalCenterIn(g.name, g)
        LayoutHelpers.AtTopIn(g.name, g, 0)
        g.health = bar(g, 520, 12)
        LayoutHelpers.AtLeftIn(g.health, g)
        LayoutHelpers.AtBottomIn(g.health, g, 2)
        LayoutHelpers.DepthOverParent(g.health, g, 2)
        LayoutHelpers.DepthOverParent(g.name, g, 3)
        bossBar = g
    end
    bossBar.name:SetText(b.nombre)
    bossBar.health:Put(b.vida, 'ffd8402a')
end

-- votes ------------------------------------------------------------------------

local window = nil

local function send(args) SimCallback({ Func = 'NPDeepCore', Args = args }) end

local function voteWindow(v)
    local g = Group(GetFrame(0))
    LayoutHelpers.SetWidth(g, 640)
    LayoutHelpers.AtHorizontalCenterIn(g, GetFrame(0))
    g.Top:Set(function() return math.floor(GetFrame(0).Height() * 0.2) end)
    g.Depth:Set(GetFrame(0):GetTopmostDepth() + 8)
    frame(g, 'f0100d0b')
    g.line:SetSolidColor(COLOR.eco)
    g.id = v.id
    g.mine = {}
    local title = label(g, v.titulo, 24, COLOR.eco, UIUtil.titleFont)
    LayoutHelpers.AtLeftTopIn(title, g, 22, 14)
    LayoutHelpers.DepthOverParent(title, g, 5)
    g.time = label(g, '', 20, 'fff0c040')
    LayoutHelpers.AtRightTopIn(g.time, g, 20, 16)
    LayoutHelpers.DepthOverParent(g.time, g, 5)
    local last = label(g, v.texto, 15, SOFT)
    LayoutHelpers.Below(last, title, 2)
    LayoutHelpers.DepthOverParent(last, g, 5)
    g.rows = {}
    for f, row in ipairs(v.filas) do
        local name = label(g, row.label, 16)
        LayoutHelpers.Below(name, last, 14)
        LayoutHelpers.DepthOverParent(name, g, 5)
        local n = table.getn(row.choices)
        local width = math.floor((596 - 8 * (n - 1)) / n)
        local R = { buttons = {} }
        local help = label(g, '', 13, SOFT)
        for c, text in ipairs(row.choices) do
            local b = Bitmap(g)
            b:SetSolidColor('ff2c3640')
            LayoutHelpers.SetDimensions(b, width, 40)
            LayoutHelpers.Below(b, name, 4)
            LayoutHelpers.AtLeftIn(b, g, 22 + (c - 1) * (width + 8))
            LayoutHelpers.DepthOverParent(b, g, 5)
            b.text = label(b, text, 15)
            LayoutHelpers.AtHorizontalCenterIn(b.text, b)
            LayoutHelpers.AtTopIn(b.text, b, 3)
            LayoutHelpers.DepthOverParent(b.text, b, 1)
            b.votes = label(b, '', 12, SOFT)
            LayoutHelpers.AtHorizontalCenterIn(b.votes, b)
            LayoutHelpers.AtTopIn(b.votes, b, 22)
            LayoutHelpers.DepthOverParent(b.votes, b, 1)
            local fila, opcion = f, c
            b.HandleEvent = function(self, ev)
                if ev.Type == 'ButtonPress' then
                    local army = GetFocusArmy()
                    if army > 0 then
                        g.mine[fila] = opcion
                        g:Paint()
                        send({ que = 'voto', id = g.id, army = army, fila = fila, opcion = opcion, listo = table.getn(v.filas) == 1 })
                    end
                    return true
                elseif ev.Type == 'MouseEnter' then
                    help:SetText(row.help[opcion] or '')
                    return true
                elseif ev.Type == 'MouseExit' then
                    g:Paint()
                    return true
                end
            end
            R.buttons[c] = b
        end
        LayoutHelpers.Below(help, R.buttons[1], 3)
        LayoutHelpers.DepthOverParent(help, g, 5)
        R.help, R.data = help, row
        g.rows[f] = R
        last = help
    end
    g.Paint = function(self)
        for f, R in ipairs(self.rows) do
            local chosen = self.mine[f]
            local wins = self.data.gana[f]
            for c, b in ipairs(R.buttons) do
                b:SetSolidColor(chosen == c and 'ff2f6f86' or wins == c and 'ff3b4a38' or 'ff2c3640')
                local n = self.data.votos[f][c]
                b.votes:SetText(n > 0 and n .. (n == 1 and ' vote' or ' votes') or wins == c and 'lobby setting' or '')
            end
            R.help:SetText(R.data.help[chosen or wins] or '')
        end
    end
    local bottom = last
    if table.getn(v.filas) > 1 then
        local ok = button(g, 'Ready', 160, function()
            local army = GetFocusArmy()
            if army > 0 then
                for f in ipairs(v.filas) do
                    send({ que = 'voto', id = g.id, army = army, fila = f, opcion = g.mine[f] or g.data.gana[f], listo = true })
                end
            end
            g:Hide()
            g.done = true
        end)
        ok.Top:Set(function() return last.Bottom() + S(14) end)
        LayoutHelpers.AtHorizontalCenterIn(ok, g)
        LayoutHelpers.DepthOverParent(ok, g, 5)
        bottom = ok
    end
    g.Bottom:Set(function() return bottom.Bottom() + S(16) end)
    g.Height:Set(function() return g.Bottom() - g.Top() end)
    return g
end

function Vote(v)
    if window and (v.fin or window.id ~= v.id) then
        window:Destroy()
        window = nil
    end
    if v.fin then return end
    if not window then window = voteWindow(v) end
    window.data = v
    window.time:SetText(v.segundos .. ' s')
    if not window.done then window:Paint() end
end

-- status panel ---------------------------------------------------------------

-- The minimap shows the area in play, not the whole mountain.
local fitted, tries = nil, 0

local function fitMinimap(span)
    if fitted == span then return end
    local cam = GetCamera('MiniMap')
    if not cam then return end
    local ok = pcall(function()
        local view = import('/lua/ui/game/minimap.lua').controls.miniMap
        local w, h = view.Width(), view.Height()
        cam:SnapTo({ 516, 20, 516 }, { 3.14159, 1.5708, 0 }, span * math.max(w, h) / math.min(w, h))
    end)
    tries = tries + 1
    -- a few times: at the start the minimap may not be there yet
    if ok and tries >= 10 then fitted, tries = span, 0 end
end

local function status(e)
    if not panel then return end
    fitMinimap(e.ambito)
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
    panel.threat:SetText(e.amenaza or '')
    if e.siega then
        panel.timer:SetText('THE REAPING')
        panel.timer:SetColor('ffff5030')
    elseif e.tiempo then
        panel.timer:SetText((e.colapso and 'Collapse in ' or 'Reaping in ') .. clock(e.tiempo))
        panel.timer:SetColor(e.tiempo < 300 and 'ffff5030' or 'fff0c040')
    else
        panel.timer:SetText('')
    end
    boss(e.jefe)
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
            g.Top:Set(function() return root.Top() + S(116) end)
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
    local placed = {}          -- big marks at the edge, so they don't cover each other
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
            if m.grande then
                for _, q in ipairs(placed) do
                    if math.abs(q[1] - px) < S(190) and math.abs(q[2] - py) < S(84) then py = q[2] + S(84) end
                end
                table.insert(placed, { px, py })
            end
            g.Left:Set(math.floor(view.Left() + px - g.Width() / 2))
            g.Top:Set(math.floor(view.Top() + py - g.Height() / 2))
            if m.alerta and not m.grande then g.halo:Show() end
            local size = m.alerta and 26 * pulse or (m.grande and (m.activo and 64 or 38) or 12) * (m.grande and pulse or 1)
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
    news, marks, shown, bossBar, window, fitted = {}, {}, {}, nil, nil, nil
    root = Group(parent)
    LayoutHelpers.FillParent(root, parent)
    root:DisableHitTest()
    root:SetNeedsFrameUpdate(true)
    root.OnFrame = function(self, dt) moveMarks(dt) end

    panel = Group(root)
    LayoutHelpers.SetDimensions(panel, WIDTH, 134)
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
    panel.threat = label(panel, '', 12, SOFT)
    LayoutHelpers.AtRightTopIn(panel.threat, panel, 12, 111)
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
    for _, c in ipairs({ panel.noiseName, panel.noiseValue, panel.noise, panel.goal1, panel.goal2, panel.facts, panel.timer, panel.threat, panel.help }) do
        LayoutHelpers.DepthOverParent(c, panel, 5)
    end

    local id = 'DeepCore'
    AddOnSyncHashedCallback(status, 'NPEstado', id)
    AddOnSyncHashedCallback(function(list) for _, d in ipairs(list) do addNews(d) end end, 'NPAvisos', id)
    AddOnSyncHashedCallback(radio, 'NPRadio', id)
    AddOnSyncHashedCallback(putMarks, 'NPMarcas', id)
    AddOnSyncHashedCallback(Play, 'NPCine', id)
    AddOnSyncHashedCallback(TheEnd, 'NPFin', id)
    AddOnSyncHashedCallback(Vote, 'NPVoto', id)

    -- A different mountain every game: the engine gives one-player skirmishes the
    -- same random numbers each time, so this computer's clock shuffles them.
    if not SessionIsReplay() then
        ForkThread(function()
            WaitSeconds(0.5)
            local clock = GetSystemTime and tonumber(GetSystemTime()) or 0
            send({ que = 'semilla', valor = math.floor(math.mod(clock * 10 + GetSystemTimeSeconds() * 1000, 1000000)) + math.random(1, 4000) })
        end)
    end

    -- without cutscenes, the briefing comes up by itself
    if tostring((SessionGetScenarioInfo().Options or {}).NPCutscenes or 1) == '0' then
        ForkThread(function() WaitSeconds(3) while window do WaitSeconds(0.5) end firstCine = false ShowHelp() end)
    end
end
