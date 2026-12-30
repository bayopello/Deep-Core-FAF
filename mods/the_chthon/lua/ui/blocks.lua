-- The pieces both of the mod's panels are made of.
local UIUtil = import('/lua/ui/uiutil.lua')
local LayoutHelpers = import('/lua/maui/layouthelpers.lua')
local Bitmap = import('/lua/maui/bitmap.lua').Bitmap
local Group = import('/lua/maui/group.lua').Group
local WrapText = import('/lua/maui/text.lua').WrapText

BACK, EDGE = 'd0100d0b', 'ff6b5236'
TEXT, SOFT = 'fff1e8da', 'ffa8998a'
local S = LayoutHelpers.ScaleNumber

function Solid(parent, c)
    local b = Bitmap(parent)
    b:SetSolidColor(c)
    b:DisableHitTest()
    return b
end

function Label(parent, t, size, c, font)
    local x = UIUtil.CreateText(parent, t, size, font or UIUtil.bodyFont)
    x:SetColor(c or TEXT)
    x:SetDropShadow(true)
    x:DisableHitTest()
    return x
end

function Frame(g, back)
    local f = Solid(g, back or BACK)
    LayoutHelpers.FillParent(f, g)
    f.Depth:Set(function() return g.Depth() end)
    local l = Solid(g, EDGE)
    LayoutHelpers.AtLeftTopIn(l, g)
    l.Bottom:Set(g.Bottom)
    LayoutHelpers.SetWidth(l, 3)
    g.line = l
end

-- A bar: `Put(0..1, colour)`
function Bar(parent, width, height)
    local g = Group(parent)
    LayoutHelpers.SetDimensions(g, width, height)
    local f = Solid(g, 'ff2a221b')
    LayoutHelpers.FillParent(f, g)
    local r = Solid(g, 'ff7ddc8c')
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
function Paragraph(parent, above, t, size, width, c, gap)
    local probe = Label(parent, '', size)
    local last = above
    for k, line in ipairs(WrapText(t, S(width), function(s) return probe:GetStringAdvance(s) end)) do
        local l = Label(parent, line, size, c)
        LayoutHelpers.Below(l, last, k == 1 and (gap or 1) or 1)
        LayoutHelpers.DepthOverParent(l, parent, 5)
        last = l
    end
    probe:Destroy()
    return last
end

function Button(parent, t, width, onClick)
    local b = Bitmap(parent)
    b:SetSolidColor('ff3a4d5c')
    LayoutHelpers.SetDimensions(b, width, 32)
    local l = Label(b, t, 16)
    LayoutHelpers.AtCenterIn(l, b)
    LayoutHelpers.DepthOverParent(l, b, 1)
    b.HandleEvent = function(self, ev)
        if ev.Type == 'MouseEnter' then self:SetSolidColor('ff55748a') return true
        elseif ev.Type == 'MouseExit' then self:SetSolidColor('ff3a4d5c') return true
        elseif ev.Type == 'ButtonPress' then onClick() return true end
    end
    return b
end
