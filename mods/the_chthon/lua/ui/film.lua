-- The films of the Chthon: MPEG-1 in movies/, and their sound in the bank ChthonFilm, a cue
-- with the same name. Over everything, with any click or key to leave it. Alone, the game waits.

local UIUtil = import('/lua/ui/uiutil.lua')
local LayoutHelpers = import('/lua/maui/layouthelpers.lua')
local Bitmap = import('/lua/maui/bitmap.lua').Bitmap
local Movie = import('/lua/maui/movie.lua').Movie

local WIDE = 1280 / 544
local on = false

-- `after`: what is done when it ends.
function Play(name, after)
    if on then return end
    on = true
    local wait = not SessionIsMultiplayer() and not SessionIsReplay() and not SessionIsPaused()
    if wait then SessionRequestPause() end
    local cover = Bitmap(GetFrame(0))
    cover:SetSolidColor('ff000000')
    LayoutHelpers.FillParent(cover, GetFrame(0))
    cover.Depth:Set(function() return GetFrame(0):GetTopmostDepth() + 10 end)
    local film = Movie(cover, '/mods/the_chthon/movies/' .. name .. '.sfd', Sound({ Bank = 'ChthonFilm', Cue = name }))
    -- all of it, with black above and below
    local all = GetFrame(0)
    film.Width:Set(function() return math.min(all.Width(), math.floor(all.Height() * WIDE)) end)
    film.Height:Set(function() return math.floor(film.Width() / WIDE) end)
    LayoutHelpers.AtCenterIn(film, all)
    LayoutHelpers.DepthOverParent(film, cover, 1)
    film:DisableHitTest()
    local gone = false
    local function leave()
        if gone then return end
        gone, on = true, false
        film:Stop()
        cover:Destroy()
        if wait and SessionIsPaused() then SessionResume() end
        if after then after() end
    end
    film.OnLoaded = function(self) self:Play() end
    film.OnFinished, film.OnStopped = leave, leave
    cover.HandleEvent = function(self, ev)
        if ev.Type == 'ButtonPress' or ev.Type == 'KeyDown' then leave() end
        return true
    end
    AddInputCapture(cover)
    local done = cover.OnDestroy
    cover.OnDestroy = function(self)
        RemoveInputCapture(self)
        if done then done(self) end
    end
    return cover
end
